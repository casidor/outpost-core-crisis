"""The game screen: runs the match, draws the world and routes input to the UI."""

from collections.abc import Callable
from functools import partial
from typing import Any

import arcade
from arcade.gui import UIView

from src.audio.music import Music
from src.controllers.camera_controller import CameraController
from src.controllers.world_controller import WorldController
from src.game.game import Game
from src.game.save import Autosaver, AutosaveResult, SaveError, save_game
from src.input.hotkeys import CELL_ACTION_KEYS, Hotkeys
from src.input.keyboard import KeyState
from src.input.mouse import MouseGestures
from src.settings import Settings
from src.ui.hud.interface import Interface
from src.ui.render.camera import WorldCamera
from src.ui.render.world_renderer import WorldRenderer
from src.ui.theme import set_ui_scale
from src.ui.ui_manager import LazyUIManager
from src.world.buildings import CommandCenter, Megastructure

ERROR_NOTICE_TIME = 5.0


class GameView(UIView):
    """One match on screen; on_menu returns to the main menu.

    Owns the Game, the world camera and renderer, the input controllers and the
    Interface. Every frame it updates the game unless the pause menu is open.
    """

    def __init__(
        self, game: Game, on_menu: Callable[[], None], settings: Settings, music: Music
    ) -> None:
        super().__init__()
        self.ui = LazyUIManager()
        self._rebuild_pending = False
        self.background_color = arcade.color.DARK_SLATE_GRAY

        self.game = game
        self.on_menu = on_menu
        self.autosaver = Autosaver(game)
        self.settings = settings
        self.music = music
        self.menu_open = False

        self.camera = WorldCamera(game.state.world)
        self.renderer = WorldRenderer(game.state.world, self.camera, game.network)
        self.keys = KeyState()
        self.camera_controller = CameraController(self.camera, self.keys)
        self.interface = self._make_interface()
        for root in self.interface.roots:
            self.add_widget(root)
        self.controller = WorldController(game, self.camera, self.blocks)
        game.state.subscribe(self._on_game_event)

        self.hotkeys = Hotkeys()
        general, camera, time, panels, cell = (
            "Загальне", "Камера", "Час", "Панелі", "Вибрана клітина"
        )
        bind = self.hotkeys.bind
        bind(arcade.key.ESCAPE, self.escape, label="Меню / скасувати", group=general)
        bind(arcade.key.F1, self.toggle_help, when=self.no_dialog, label="Довідка", group=general)
        bind(arcade.key.M, self.toggle_music, label="Музика", group=general)
        bind(arcade.key.F3, self.toggle_fps, when=self.active, label="Показати FPS", group=general)
        bind(arcade.key.R, self.restart, when=self.finished, label="Нова гра після кінця", group=general)
        bind(
            arcade.key.HOME,
            self.center_on_base,
            when=self.active,
            label="Камера до командного центру",
            group=camera,
        )
        bind(arcade.key.SPACE, game.clock.toggle_pause, when=self.playing, label="Пауза", group=time)
        for key, speed in ((arcade.key.KEY_1, 1), (arcade.key.KEY_2, 2), (arcade.key.KEY_3, 3)):
            bind(
                key,
                partial(game.clock.set_speed, speed),
                when=self.playing,
                label=f"Швидкість ×{speed}",
                group=time,
            )
        sections = (
            (arcade.key.B, "build", "Панель будівництва"),
            (arcade.key.E, "energy", "Панель енергії"),
            (arcade.key.P, "production", "Панель виробництва"),
        )
        for key, section, label in sections:
            bind(key, partial(self.toggle_section, section), when=self.playing, label=label, group=panels)
        bind(arcade.key.H, self.toggle_heat, when=self.playing, label="Карта тепла", group=panels)
        cell_actions = (
            ("demolish", self.demolish, "Знести"),
            ("restore", self.restore, "Відновити руїну"),
            ("toggle", self.toggle, "Увімкнути / вимкнути"),
            ("aim", self.aim, "Навести імпульс"),
        )
        for command, handler, label in cell_actions:
            for key in CELL_ACTION_KEYS[command]:
                bind(
                    key,
                    partial(self.act_on_selected, handler),
                    when=self.has_selection,
                    label=label,
                    group=cell,
                )

        self.mouse = MouseGestures()
        self.mouse.bind_press(arcade.MOUSE_BUTTON_LEFT, self.field_click)
        self.mouse.bind_click(arcade.MOUSE_BUTTON_RIGHT, lambda x, y: self.clear_tool())
        self.mouse.bind_drag(arcade.MOUSE_BUTTON_RIGHT, self.camera_controller.drag)
        self.mouse.bind_drag(arcade.MOUSE_BUTTON_MIDDLE, self.camera_controller.drag)

    def _make_interface(self) -> Interface:
        game = self.game
        return Interface(
            game.state,
            game.clock,
            game.network,
            self.renderer.show_heat,
            on_select=self.select_tool,
            on_clear_tool=self.clear_tool,
            on_demolish=self.demolish,
            on_toggle=self.toggle,
            on_aim=self.aim,
            on_restore=self.restore,
            on_deselect=self.deselect,
            on_toggle_heat=self.renderer.toggle_heat,
            on_pause=self.open_menu,
            on_resume=self.close_menu,
            on_save=self.save,
            on_load=self.load,
            on_menu=self.exit_to_menu,
            on_restart=self.restart,
            on_toggle_pause=game.clock.toggle_pause,
            on_set_speed=game.clock.set_speed,
            on_set_target=game.state.set_target,
            on_ui_scale=self.change_ui_scale,
            hotkeys=lambda: self.hotkeys.infos,
            settings=self.settings,
            music=self.music,
        )

    def change_ui_scale(self, scale: float) -> None:
        set_ui_scale(scale)
        self._rebuild_pending = True

    def _rebuild_interface(self) -> None:
        """Recreate all UI at the new scale, keeping tool, selection and open menus."""
        self._rebuild_pending = False
        for root in self.interface.roots:
            self.ui.remove(root)
        self.interface.dispose()
        self.interface = self._make_interface()
        for root in self.interface.roots:
            self.add_widget(root)
        self.interface.set_selected(self.controller.tool)
        self.interface.inspect(self.controller.selected_cell)
        self.interface.show_pause(self.menu_open)
        if self.menu_open:
            self.interface.open_settings()

    def on_show_view(self) -> None:
        super().on_show_view()
        self.window.push_handlers(on_close=self._on_window_close)

    def on_hide_view(self) -> None:
        self.window.remove_handlers(on_close=self._on_window_close)
        super().on_hide_view()

    def _on_window_close(self) -> None:
        """Autosave when the window is closed during a match."""
        self.autosaver.save_now()

    def on_resize(self, width: int, height: int) -> None:
        super().on_resize(width, height)
        self.camera.resize()

    def on_draw(self) -> None:
        self.clear()
        controller = self.controller
        placement = controller.placement
        self.renderer.draw(
            controller.hover,
            controller.selected_cell,
            controller.tool,
            controller.aiming,
            placement is not None and placement[0],
        )
        self.ui.draw()

    def on_key_press(self, symbol: int, modifiers: int) -> bool | None:
        if self.hotkeys.handle(symbol):
            return True
        if self.active():
            self.keys.press(symbol)
        return None

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        self.keys.release(symbol)

    def active(self) -> bool:
        """Field input is accepted: no menu is open."""
        return not self.menu_open

    def playing(self) -> bool:
        return self.active() and self.game.state.playing

    def finished(self) -> bool:
        return self.active() and not self.game.state.playing

    def has_selection(self) -> bool:
        return self.playing() and self.controller.selected_cell is not None

    def act_on_selected(self, command: Callable[[int, int], None]) -> None:
        """Run a cell command on the selected cell, like the inspector buttons do."""
        cell = self.controller.selected_cell
        if cell is not None:
            command(*cell)

    def escape(self) -> None:
        """Esc closes the top layer: dialog, sub-menu, menu, tool, selection, panel."""
        if self.interface.dialog_open:
            self.interface.close_dialog()
        elif self.interface.saves_open:
            self.interface.escape_saves()
        elif self.interface.settings_open:
            self.interface.close_settings()
        elif self.interface.help_open:
            self.interface.close_help()
        elif self.menu_open:
            self.close_menu()
        elif self.controller.busy:
            self.clear_tool()
        elif self.controller.selected_cell is not None:
            self.deselect()
        elif self.interface.panel_open:
            self.interface.close_panels()
        else:
            self.open_menu()

    def on_update(self, delta_time: float) -> None:
        if self._rebuild_pending:
            self._rebuild_interface()
        placement = self.controller.placement
        self.interface.update(
            arcade.get_fps(),
            delta_time,
            self.controller.hover,
            self.controller.mouse,
            self.renderer.show_heat,
            "" if placement is None or placement[0] else placement[1],
        )
        if not self.menu_open:
            self.renderer.update(delta_time * self.game.clock.rate)
            self.game.update(delta_time)
            result = self.autosaver.update()
            if result is AutosaveResult.SAVED:
                self.interface.show_saved()
            elif result is AutosaveResult.FAILED:
                self.interface.notify("Автозбереження не вдалося", ERROR_NOTICE_TIME)
            self.camera_controller.update(delta_time)
            self.controller.update()
        if not self.game.state.playing:
            if self.controller.busy:
                self.clear_tool()
            if self.controller.selected_cell is not None:
                self.deselect()

    def blocks(self, x: float, y: float) -> bool:
        return self.interface.blocks(x, y)

    def on_mouse_motion(self, x: int, y: int, dx: int, dy: int) -> None:
        self.controller.mouse_move(x, y)

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int) -> None:
        if self.active() and not self.blocks(x, y):
            self.mouse.press(x, y, button)

    def on_mouse_drag(
        self, x: int, y: int, dx: int, dy: int, buttons: int, modifiers: int
    ) -> None:
        self.controller.mouse_move(x, y)
        self.mouse.drag(x, y, dx, dy, buttons)

    def on_mouse_release(self, x: int, y: int, button: int, modifiers: int) -> None:
        self.mouse.release(x, y, button)

    def on_mouse_scroll(self, x: int, y: int, scroll_x: int, scroll_y: int) -> None:
        if self.active() and not self.blocks(x, y):
            self.camera_controller.zoom_at(x, y, scroll_y)

    def field_click(self, x: float, y: float) -> None:
        """Left click on the field: build, aim or select, and show why it failed."""
        if not self.game.state.playing:
            return
        reason = self.controller.click(x, y)
        if reason:
            self.interface.notify(reason)
        self.interface.inspect(self.controller.selected_cell)

    def select_tool(self, kind: str) -> None:
        self.interface.set_selected(self.controller.select_tool(kind))

    def demolish(self, x: int, y: int) -> None:
        """Demolish a building; the megastructure first asks for confirmation."""
        ok, reason = self.game.builder.can_demolish(x, y)
        if not ok:
            self.interface.notify(reason)
            return
        if isinstance(self.game.state.world.buildings.get(x, y), Megastructure):
            self.interface.confirm(
                "Знести мегаструктуру? Прогрес зарядки буде втрачено.",
                partial(self._demolish_now, x, y),
            )
            return
        self._demolish_now(x, y)

    def _demolish_now(self, x: int, y: int) -> None:
        ok, reason = self.game.builder.demolish(x, y)
        if not ok:
            self.interface.notify(reason)

    def toggle(self, x: int, y: int) -> None:
        ok, reason = self.game.builder.toggle(x, y)
        if not ok:
            self.interface.notify(reason)

    def restore(self, x: int, y: int) -> None:
        ok, reason = self.game.builder.restore(x, y)
        if not ok:
            self.interface.notify(reason)

    def aim(self, x: int, y: int) -> None:
        """Start aiming the pulse emitter at (x, y) if it can fire."""
        ok, reason = self.game.defense.check_pulse((x, y))
        if not ok:
            self.interface.notify(reason)
            return
        self.controller.start_aim((x, y))
        self.interface.set_selected(None)

    def _on_game_event(self, event: str, *args: Any) -> None:
        if event == "pulse_fired":
            self.renderer.aim_renderer.add_ring(*args)

    def deselect(self) -> None:
        self.controller.deselect()
        self.interface.close_inspector()

    def clear_tool(self) -> None:
        self.controller.clear_tool()
        self.interface.set_selected(None)

    def open_menu(self) -> None:
        self.menu_open = True
        self.keys.clear()
        self.mouse.clear()
        self.interface.show_pause(True)

    def close_menu(self) -> None:
        self.menu_open = False
        self.interface.show_pause(False)

    def no_dialog(self) -> bool:
        return not self.interface.dialog_open

    def toggle_help(self) -> None:
        """F1: open help over the pause menu, or close both if help is open."""
        if self.interface.help_open:
            self.close_menu()
            return
        self.open_menu()
        self.interface.open_help()

    def toggle_heat(self) -> None:
        self.interface.toggle_heat()

    def toggle_fps(self) -> None:
        self.interface.toggle_fps()

    def toggle_section(self, section: str) -> None:
        self.interface.toggle_section(section)

    def center_on_base(self) -> None:
        """Move the camera to the command center; stays put if there is none."""
        for x, y, building in self.game.state.world.buildings.occupied():
            if isinstance(building, CommandCenter):
                self.camera.center_on((x, y))
                return

    def toggle_music(self) -> None:
        enabled = self.music.toggle()
        self.interface.notify(f"Музика: {'так' if enabled else 'ні'}")

    def exit_to_menu(self) -> None:
        """Autosave and leave; if saving fails, ask before leaving without it."""
        if self.autosaver.save_now() is AutosaveResult.FAILED:
            self.interface.confirm_exit(
                "Не вдалося зберегти гру. Вийти без збереження?", self.on_menu
            )
            return
        self.on_menu()

    def save(self, path: str) -> None:
        try:
            save_game(self.game, path)
        except OSError:
            self.interface.show_error("Не вдалося зберегти гру")
            return
        self.interface.show_saved()
        self.interface.notify("Збережено")

    def load(self, path: str) -> None:
        try:
            game = Game.from_save(path, self.settings.telemetry)
        except (OSError, SaveError):
            self.interface.close_loads()
            self.interface.notify(
                "Немає збереження або файл пошкоджено", ERROR_NOTICE_TIME
            )
            return
        self.window.show_view(GameView(game, self.on_menu, self.settings, self.music))

    def restart(self) -> None:
        """New match with the same world settings."""
        self.window.show_view(
            GameView(
                Game.new(self.settings.telemetry, self.game.state.world.config),
                self.on_menu,
                self.settings,
                self.music,
            )
        )