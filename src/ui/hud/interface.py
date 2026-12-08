from collections.abc import Iterator

from arcade.gui import UIAnchorLayout, UIWidget

from src.ui.hud.bottom_bar import BottomBar
from src.ui.hud.hover_info import HoverInfo
from src.ui.hud.hud import NOTICE_TIME, Hud
from src.ui.hud.tooltip import Tooltip
from src.ui.inspector.inspector import Inspector
from src.ui.menus.confirm_dialog import ConfirmDialog
from src.ui.menus.error_dialog import ErrorDialog
from src.ui.menus.pause_menu import PauseMenu
from src.ui.menus.save_menu import LOAD, SAVE, SaveMenu
from src.ui.menus.settings_menu import SettingsMenu
from src.ui.names import building_name, difficulty_name, map_type_name
from src.ui.widgets import Blocker, Button

EVENT_NOTICE_TIME = 5.0
PANEL_REFRESH = 0.25
EVENT_TEXTS = {
    "corrosion_started": lambda x, y: f"Віддалені спостерігачі помітили невідому речовину: формується ядро ({x}, {y})",
    "corrosion_returned": lambda x, y: f"Сформувалося нове ядро корозії ({x}, {y})",
    "building_ruined": lambda building: (
        f"Корозія зруйнувала: {building_name(building.spec.kind)} ({building.x}, {building.y})"
    ),
    "core_incoming": lambda x, y: f"Вірус готує нове ядро корозії ({x}, {y})",
    "core_empowered": lambda core: f"Ядро корозії посилилось ({core.x}, {core.y})",
    "core_destroyed": lambda core: f"Ядро корозії знищено ({core.x}, {core.y})",
}


def world_summary(world):
    config = world.config
    return (
        f"{map_type_name(config.map_type)} · {difficulty_name(config.difficulty)}"
        f" · seed {world.seed}"
    )


class Interface:
    def __init__(
        self,
        state,
        clock,
        network,
        show_heat,
        on_select,
        on_clear_tool,
        on_demolish,
        on_toggle,
        on_aim,
        on_restore,
        on_deselect,
        on_toggle_heat,
        on_pause,
        on_resume,
        on_save,
        on_load,
        on_menu,
        on_restart,
        on_toggle_pause,
        on_set_speed,
        on_set_target,
        on_ui_scale,
        settings,
        music,
    ):
        self._panel_left = 0.0
        self._panel_elapsed = 0.0
        self.hud = Hud(
            state, clock, network, settings, on_restart, on_menu, on_toggle_pause, on_set_speed
        )
        commands = {
            "demolish": on_demolish,
            "toggle": on_toggle,
            "aim": on_aim,
            "restore": on_restore,
        }
        self.inspector = Inspector(state.world, network, commands, on_deselect)
        self.bottom_bar = BottomBar(
            on_select,
            on_clear_tool,
            on_toggle_heat,
            on_pause,
            show_heat,
            network,
            state,
            on_set_target,
        )
        self._on_save = on_save
        self.pause_menu = PauseMenu(
            on_resume,
            self.open_saves,
            self.open_loads,
            self.open_settings,
            on_menu,
            world_summary(state.world),
        )
        self.settings_menu = SettingsMenu(settings, music, self.close_settings, on_ui_scale)
        self.save_menu = SaveMenu(SAVE, self._save_to, self.close_saves)
        self.load_menu = SaveMenu(LOAD, on_load, self.close_loads, confirm_load=True)
        self.error_dialog = ErrorDialog()
        self.exit_dialog = ConfirmDialog()
        self.dialogs = UIAnchorLayout()
        self.dialogs.add(self.error_dialog.panel, anchor_x="center", anchor_y="center")
        self.dialogs.add(self.exit_dialog.panel, anchor_x="center", anchor_y="center")
        self._menu_open = False
        self.tooltip = Tooltip()
        self.hover_info = HoverInfo()
        self.world = state.world
        self._state = state
        self._finished = False
        state.subscribe(self._on_game_event)

    def dispose(self):
        self._state.unsubscribe(self._on_game_event)
        self.inspector.dispose()

    def _on_game_event(self, event, *args):
        text = EVENT_TEXTS.get(event)
        if text is not None:
            self.hud.notify(text(*args), EVENT_NOTICE_TIME, accent="violet")

    @property
    def roots(self):
        return [
            self.hud.root,
            self.inspector.root,
            self.bottom_bar.root,
            self.pause_menu.root,
            self.settings_menu.root,
            self.save_menu.root,
            self.load_menu.root,
            self.dialogs,
            self.hover_info.root,
            self.tooltip.root,
        ]

    def _visible_widgets(self) -> Iterator[UIWidget]:
        for root in self.roots:
            yield from self._walk(root)

    @classmethod
    def _walk(cls, widget: UIWidget) -> Iterator[UIWidget]:
        if not widget.visible:
            return
        yield widget
        for child in widget.children:
            yield from cls._walk(child)

    def blocks(self, x, y):
        point = (x, y)
        return any(
            isinstance(widget, Blocker) and widget.rect.point_in_rect(point)
            for widget in self._visible_widgets()
        )

    def _hovered_tooltip_button(self):
        for widget in self._visible_widgets():
            if isinstance(widget, Button) and widget.tooltip and widget.hovered:
                return widget
        return None

    def update(self, fps, delta_time, hover, mouse, show_heat):
        if not self._state.playing and not self._finished:
            self._finish()
        self.hover_info.update(self._hover_lines(hover, show_heat), mouse)
        self.tooltip.update(self._hovered_tooltip_button())
        self.hud.update_controls()
        self._panel_elapsed += delta_time
        self._panel_left -= delta_time
        if self._panel_left > 0:
            return
        self.hud.update(fps, self._panel_elapsed)
        self.inspector.update(self._panel_elapsed)
        self.bottom_bar.update()
        self._panel_elapsed = 0.0
        self._panel_left = PANEL_REFRESH

    def _finish(self):
        self._finished = True
        self.close_panels()
        self.close_inspector()
        self._set_enabled(False)

    def _set_enabled(self, enabled):
        self.bottom_bar.set_enabled(enabled)
        self.inspector.set_enabled(enabled)
        self.hud.set_enabled(enabled)

    def _hover_lines(self, cell, show_heat):
        if cell is None:
            return []
        world = self.world
        lines = []
        if show_heat:
            lines.append(f"Тепло: {world.heat[cell]:.1f}")
        if world.corrosion.infected(*cell):
            lines.append(f"Корозія: {world.corrosion.intensity(*cell):.0%}")
        return lines

    def notify(self, text, duration=NOTICE_TIME):
        self.hud.notify(text, duration)

    def show_saved(self):
        self.hud.show_saved()

    def toggle_fps(self):
        self.hud.toggle_fps()

    def set_selected(self, kind):
        self.bottom_bar.set_selected(kind)

    def inspect(self, cell):
        self.inspector.inspect(cell)

    def close_inspector(self):
        self.inspector.close()

    def toggle_section(self, section):
        self.bottom_bar.toggle(section)

    @property
    def panel_open(self):
        return self.bottom_bar.panel_open

    def close_panels(self):
        self.bottom_bar.close_panels()

    @property
    def settings_open(self):
        return self.settings_menu.visible

    def open_settings(self):
        self.pause_menu.visible = False
        self.settings_menu.visible = True

    def close_settings(self):
        self.settings_menu.visible = False
        self.pause_menu.visible = True

    @property
    def saves_open(self):
        return self.save_menu.visible or self.load_menu.visible

    def open_saves(self):
        self.pause_menu.visible = False
        self.save_menu.visible = True

    def close_saves(self):
        self.save_menu.visible = False
        self.pause_menu.visible = True

    def open_loads(self):
        self.pause_menu.visible = False
        self.load_menu.visible = True

    def close_loads(self):
        self.load_menu.visible = False
        self.pause_menu.visible = True

    def escape_saves(self):
        menu = self.save_menu if self.save_menu.visible else self.load_menu
        menu.escape()

    def _save_to(self, path):
        self.close_saves()
        self._on_save(path)

    @property
    def dialog_open(self):
        return self.error_dialog.visible or self.exit_dialog.visible

    def show_error(self, message):
        """Modal error with OK; the pause menu hides behind it and comes back after."""
        self.pause_menu.visible = False
        self.error_dialog.show(message, on_close=self._after_dialog)

    def confirm_exit(self, message, on_exit):
        """Ask before leaving when the progress could not be saved."""
        self.pause_menu.visible = False
        self.exit_dialog.show(message, on_exit, on_close=self._after_dialog)

    def close_dialog(self):
        if self.error_dialog.visible:
            self.error_dialog.close()
        if self.exit_dialog.visible:
            self.exit_dialog.close()

    def _after_dialog(self):
        self.pause_menu.visible = self._menu_open

    def show_pause(self, visible):
        self._menu_open = visible
        self.pause_menu.visible = visible
        self.settings_menu.visible = False
        self.save_menu.visible = False
        self.load_menu.visible = False
        self.hud.set_menu_open(visible)
        self._set_enabled(not visible and self._state.playing)