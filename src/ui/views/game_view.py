from functools import partial

import arcade
from arcade.gui import UIView

from src.controllers.camera_controller import CameraController
from src.controllers.world_controller import WorldController
from src.game.game import Game
from src.game.save import Autosaver, AutosaveResult, SaveError, save_game
from src.input.hotkeys import Hotkeys
from src.input.keyboard import KeyState
from src.input.mouse import MouseGestures
from src.ui.hud.interface import Interface
from src.ui.render.camera import WorldCamera
from src.ui.render.world_renderer import WorldRenderer
from src.ui.theme import set_ui_scale
from src.ui.ui_manager import LazyUIManager

ERROR_NOTICE_TIME = 5.0


class GameView(UIView):
    def __init__(self, game, on_menu, settings, music):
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
        self.hotkeys.bind(arcade.key.ESCAPE, self.escape)
        self.hotkeys.bind(arcade.key.M, self.toggle_music)
        self.hotkeys.bind(arcade.key.F3, self.interface.toggle_fps, when=self.active)
        self.hotkeys.bind(arcade.key.R, self.restart, when=self.finished)
        self.hotkeys.bind(arcade.key.SPACE, game.clock.toggle_pause, when=self.playing)
        sections = ((arcade.key.B, "build"), (arcade.key.E, "energy"), (arcade.key.P, "production"))
        for key, section in sections:
            self.hotkeys.bind(key, partial(self.interface.toggle_section, section), when=self.playing)
        for key, speed in ((arcade.key.KEY_1, 1), (arcade.key.KEY_2, 2), (arcade.key.KEY_3, 3)):
            self.hotkeys.bind(key, partial(game.clock.set_speed, speed), when=self.playing)

        self.mouse = MouseGestures()
        self.mouse.bind_press(arcade.MOUSE_BUTTON_LEFT, self.field_click)
        self.mouse.bind_click(arcade.MOUSE_BUTTON_RIGHT, lambda x, y: self.clear_tool())
        self.mouse.bind_drag(arcade.MOUSE_BUTTON_RIGHT, self.camera_controller.drag)
        self.mouse.bind_drag(arcade.MOUSE_BUTTON_MIDDLE, self.camera_controller.drag)

    def _make_interface(self):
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
            settings=self.settings,
            music=self.music,
        )

    def change_ui_scale(self, scale):
        set_ui_scale(scale)
        self._rebuild_pending = True

    def _rebuild_interface(self):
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

    def on_show_view(self):
        super().on_show_view()
        self.window.push_handlers(on_close=self._on_window_close)

    def on_hide_view(self):
        self.window.remove_handlers(on_close=self._on_window_close)
        super().on_hide_view()

    def _on_window_close(self):
        self.autosaver.save_now()

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.camera.resize()

    def on_draw(self):
        self.clear()
        controller = self.controller
        self.renderer.draw(
            controller.hover, controller.selected_cell, controller.tool, controller.aiming
        )
        self.ui.draw()

    def on_key_press(self, symbol, modifiers):
        if self.hotkeys.handle(symbol):
            return True
        if self.active():
            self.keys.press(symbol)

    def on_key_release(self, symbol, modifiers):
        self.keys.release(symbol)

    def active(self):
        return not self.menu_open

    def playing(self):
        return self.active() and self.game.state.playing

    def finished(self):
        return self.active() and not self.game.state.playing

    def escape(self):
        if self.interface.dialog_open:
            self.interface.close_dialog()
        elif self.interface.saves_open:
            self.interface.escape_saves()
        elif self.interface.settings_open:
            self.interface.close_settings()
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

    def on_update(self, delta_time):
        if self._rebuild_pending:
            self._rebuild_interface()
        self.interface.update(
            arcade.get_fps(),
            delta_time,
            self.controller.hover,
            self.controller.mouse,
            self.renderer.show_heat,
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

    def blocks(self, x, y):
        return self.interface.blocks(x, y)

    def on_mouse_motion(self, x, y, dx, dy):
        self.controller.mouse_move(x, y)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.active() and not self.blocks(x, y):
            self.mouse.press(x, y, button)

    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        self.controller.mouse_move(x, y)
        self.mouse.drag(x, y, dx, dy, buttons)

    def on_mouse_release(self, x, y, button, modifiers):
        self.mouse.release(x, y, button)

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if self.active() and not self.blocks(x, y):
            self.camera_controller.zoom_at(x, y, scroll_y)

    def field_click(self, x, y):
        if not self.game.state.playing:
            return
        reason = self.controller.click(x, y)
        if reason:
            self.interface.notify(reason)
        self.interface.inspect(self.controller.selected_cell)

    def select_tool(self, kind):
        self.interface.set_selected(self.controller.select_tool(kind))

    def demolish(self, x, y):
        ok, reason = self.game.builder.demolish(x, y)
        if not ok:
            self.interface.notify(reason)

    def toggle(self, x, y):
        ok, reason = self.game.builder.toggle(x, y)
        if not ok:
            self.interface.notify(reason)

    def restore(self, x, y):
        ok, reason = self.game.builder.restore(x, y)
        if not ok:
            self.interface.notify(reason)

    def aim(self, x, y):
        ok, reason = self.game.defense.check_pulse((x, y))
        if not ok:
            self.interface.notify(reason)
            return
        self.controller.start_aim((x, y))
        self.interface.set_selected(None)

    def _on_game_event(self, event, *args):
        if event == "pulse_fired":
            self.renderer.aim_renderer.add_ring(*args)

    def deselect(self):
        self.controller.deselect()
        self.interface.close_inspector()

    def clear_tool(self):
        self.controller.clear_tool()
        self.interface.set_selected(None)

    def open_menu(self):
        self.menu_open = True
        self.keys.clear()
        self.mouse.clear()
        self.interface.show_pause(True)

    def close_menu(self):
        self.menu_open = False
        self.interface.show_pause(False)

    def toggle_music(self):
        enabled = self.music.toggle()
        self.interface.notify(f"Музика: {'так' if enabled else 'ні'}")

    def exit_to_menu(self):
        if self.autosaver.save_now() is AutosaveResult.FAILED:
            self.interface.confirm_exit(
                "Не вдалося зберегти гру. Вийти без збереження?", self.on_menu
            )
            return
        self.on_menu()

    def save(self, path):
        try:
            save_game(self.game, path)
        except OSError:
            self.interface.show_error("Не вдалося зберегти гру")
            return
        self.interface.show_saved()
        self.interface.notify("Збережено")

    def load(self, path):
        try:
            game = Game.from_save(path)
        except (OSError, SaveError):
            self.interface.close_loads()
            self.interface.notify(
                "Немає збереження або файл пошкоджено", ERROR_NOTICE_TIME
            )
            return
        self.window.show_view(GameView(game, self.on_menu, self.settings, self.music))

    def restart(self):
        self.window.show_view(
            GameView(
                Game.new(self.settings.telemetry, self.game.state.world.config),
                self.on_menu,
                self.settings,
                self.music,
            )
        )