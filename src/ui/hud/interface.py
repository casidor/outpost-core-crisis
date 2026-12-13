"""Interface: every in-game UI piece in one place, and the rules of which is open.

GameView talks only to Interface; Interface owns the HUD, bottom bar, inspector,
menus, dialogs, tooltip and hover box, and decides what is shown on top of what.
"""

from collections.abc import Callable, Iterator
from typing import Any

from arcade.gui import UIAnchorLayout, UIWidget

from src.audio.music import Music
from src.game.clock import Clock
from src.game.network import NetworkSystem
from src.game.state import GameState
from src.settings import Settings
from src.ui.hud.bottom_bar import BottomBar
from src.ui.hud.hover_info import HoverInfo
from src.ui.hud.hud import NOTICE_TIME, Hud
from src.ui.hud.production_panel import TargetHandler
from src.ui.hud.tooltip import Tooltip
from src.ui.inspector.inspector import Command, Inspector
from src.ui.menus.confirm_dialog import ConfirmDialog
from src.ui.menus.error_dialog import ErrorDialog
from src.ui.menus.help_menu import HelpMenu
from src.ui.menus.pause_menu import PauseMenu
from src.ui.menus.save_menu import LOAD, SAVE, SaveMenu
from src.ui.menus.settings_menu import SettingsMenu
from src.ui.names import STAGE_NAMES, building_name, difficulty_name, map_type_name
from src.ui.widgets import Blocker, Button
from src.world.layer import Cell
from src.world.world import World

Action = Callable[[], None]
PathHandler = Callable[[str], None]

EVENT_NOTICE_TIME = 5.0
PANEL_REFRESH = 0.25
EVENT_TEXTS: dict[str, Callable[..., str]] = {
    "corrosion_started": lambda x, y: f"Віддалені спостерігачі помітили невідому речовину: формується ядро ({x}, {y})",
    "corrosion_returned": lambda x, y: f"Сформувалося нове ядро корозії ({x}, {y})",
    "building_ruined": lambda building: (
        f"Корозія зруйнувала: {building_name(building.spec.kind)} ({building.x}, {building.y})"
    ),
    "core_incoming": lambda x, y: f"Вірус готує нове ядро корозії ({x}, {y})",
    "core_empowered": lambda core: f"Ядро корозії посилилось ({core.x}, {core.y})",
    "core_destroyed": lambda core: f"Ядро корозії знищено ({core.x}, {core.y})",
    "final_started": lambda: "Мегаструктура почала синхронізацію — вірус це відчув",
    "final_stage": lambda stage: f"Стадія {stage}: {STAGE_NAMES[stage]}",
    "megastructure_fell": lambda stage: (
        f"Мегаструктуру зруйновано — заряд скинуто до початку стадії {stage}"
    ),
}


def world_summary(world: World) -> str:
    """"Map type · difficulty · seed N" line for the pause menu."""
    config = world.config
    return (
        f"{map_type_name(config.map_type)} · {difficulty_name(config.difficulty)}"
        f" · seed {world.seed}"
    )


class Interface:
    """All in-game UI; the on_* callbacks are GameView actions the widgets trigger."""

    def __init__(
        self,
        state: GameState,
        clock: Clock,
        network: NetworkSystem,
        show_heat: bool,
        on_select: Callable[[str], None],
        on_clear_tool: Action,
        on_demolish: Command,
        on_toggle: Command,
        on_aim: Command,
        on_restore: Command,
        on_deselect: Action,
        on_toggle_heat: Callable[[], bool],
        on_pause: Action,
        on_help: Action,
        on_resume: Action,
        on_save: PathHandler,
        on_load: PathHandler,
        on_menu: Action,
        on_restart: Action,
        on_toggle_pause: Action,
        on_set_speed: Callable[[int], None],
        on_set_target: TargetHandler,
        on_ui_scale: Callable[[float], None],
        settings: Settings,
        music: Music,
    ) -> None:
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
            on_help,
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
            self.open_help,
            on_menu,
            world_summary(state.world),
        )
        self.settings_menu = SettingsMenu(settings, music, self.close_settings, on_ui_scale)
        self.help_menu = HelpMenu(self.close_help)
        self.save_menu = SaveMenu(SAVE, self._save_to, self.close_saves)
        self.load_menu = SaveMenu(LOAD, on_load, self.close_loads, confirm_load=True)
        self.error_dialog = ErrorDialog()
        self.confirm_dialog = ConfirmDialog()
        self.dialogs = UIAnchorLayout()
        self.dialogs.add(self.error_dialog.panel, anchor_x="center", anchor_y="center")
        self.dialogs.add(self.confirm_dialog.panel, anchor_x="center", anchor_y="center")
        self._menu_open = False
        self.tooltip = Tooltip()
        self.hover_info = HoverInfo()
        self.world = state.world
        self._state = state
        self._finished = False
        state.subscribe(self._on_game_event)

    def dispose(self) -> None:
        """Unsubscribe from the game; call before the interface is rebuilt."""
        self._state.unsubscribe(self._on_game_event)
        self.inspector.dispose()

    def _on_game_event(self, event: str, *args: Any) -> None:
        text = EVENT_TEXTS.get(event)
        if text is not None:
            self.hud.notify(text(*args), EVENT_NOTICE_TIME, accent="violet")

    @property
    def roots(self) -> list[UIWidget]:
        """Top-level widgets to add to the UI manager, bottom to top."""
        return [
            self.hud.root,
            self.inspector.root,
            self.bottom_bar.root,
            self.pause_menu.root,
            self.settings_menu.root,
            self.help_menu.root,
            self.save_menu.root,
            self.load_menu.root,
            self.dialogs,
            self.tooltip.root,
        ]

    @property
    def overlay_roots(self) -> list[UIWidget]:
        """Widgets that follow the mouse, for a UI manager of their own.

        arcade.gui renders a manager's widgets into one surface, so moving a widget
        re-renders all of them; apart, the moving box re-renders only itself.
        """
        return [self.hover_info.root]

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

    def blocks(self, x: float, y: float) -> bool:
        """True if a visible panel covers the point: the click is not for the field."""
        point = (x, y)
        return any(
            isinstance(widget, Blocker) and widget.rect.point_in_rect(point)
            for widget in self._visible_widgets()
        )

    def _hovered_tooltip_button(self) -> Button | None:
        for widget in self._visible_widgets():
            if isinstance(widget, Button) and widget.tooltip and widget.hovered:
                return widget
        return None

    def update(
        self,
        fps: float,
        delta_time: float,
        hover: Cell | None,
        mouse: tuple[float, float] | None,
        show_heat: bool,
        blocked_reason: str = "",
    ) -> None:
        """Per-frame update; panels with text refresh every PANEL_REFRESH seconds.

        blocked_reason is why the active building cannot go on the hovered cell.
        """
        if not self._state.playing and not self._finished:
            self._finish()
        self.hover_info.update(self._hover_lines(hover, show_heat, blocked_reason), mouse)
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

    def _finish(self) -> None:
        """Game over: close panels and disable controls, once."""
        self._finished = True
        self.close_panels()
        self.close_inspector()
        self._set_enabled(False)

    def _set_enabled(self, enabled: bool) -> None:
        self.bottom_bar.set_enabled(enabled)
        self.inspector.set_enabled(enabled)
        self.hud.set_enabled(enabled)

    def _hover_lines(self, cell: Cell | None, show_heat: bool, blocked_reason: str) -> list[str]:
        if cell is None:
            return []
        world = self.world
        lines: list[str] = [blocked_reason] if blocked_reason else []
        if show_heat:
            lines.append(f"Тепло: {world.heat[cell]:.1f}")
        if world.corrosion.infected(*cell):
            lines.append(f"Корозія: {world.corrosion.intensity(*cell):.0%}")
        return lines

    def notify(self, text: str, duration: float = NOTICE_TIME) -> None:
        self.hud.notify(text, duration)

    def show_saved(self) -> None:
        self.hud.show_saved()

    def toggle_fps(self) -> None:
        self.hud.toggle_fps()

    def set_selected(self, kind: str | None) -> None:
        self.bottom_bar.set_selected(kind)

    def inspect(self, cell: Cell | None) -> None:
        self.inspector.inspect(cell)

    def close_inspector(self) -> None:
        self.inspector.close()

    def toggle_heat(self) -> None:
        self.bottom_bar.toggle_heat()

    def toggle_section(self, section: str) -> None:
        self.bottom_bar.toggle(section)

    @property
    def panel_open(self) -> bool:
        return self.bottom_bar.panel_open

    def close_panels(self) -> None:
        self.bottom_bar.close_panels()

    @property
    def settings_open(self) -> bool:
        return self.settings_menu.visible

    def open_settings(self) -> None:
        self.pause_menu.visible = False
        self.settings_menu.visible = True

    def close_settings(self) -> None:
        self.settings_menu.visible = False
        self.pause_menu.visible = True

    @property
    def help_open(self) -> bool:
        return self.help_menu.visible

    def open_help(self) -> None:
        self.pause_menu.visible = False
        self.help_menu.visible = True

    def close_help(self) -> None:
        self.help_menu.visible = False
        self.pause_menu.visible = True

    @property
    def saves_open(self) -> bool:
        return self.save_menu.visible or self.load_menu.visible

    def open_saves(self) -> None:
        self.pause_menu.visible = False
        self.save_menu.visible = True

    def close_saves(self) -> None:
        self.save_menu.visible = False
        self.pause_menu.visible = True

    def open_loads(self) -> None:
        self.pause_menu.visible = False
        self.load_menu.visible = True

    def close_loads(self) -> None:
        self.load_menu.visible = False
        self.pause_menu.visible = True

    def escape_saves(self) -> None:
        menu = self.save_menu if self.save_menu.visible else self.load_menu
        menu.escape()

    def _save_to(self, path: str) -> None:
        """Close the save menu first, so the pause menu does not hide an error."""
        self.close_saves()
        self._on_save(path)

    @property
    def dialog_open(self) -> bool:
        return self.error_dialog.visible or self.confirm_dialog.visible

    def show_error(self, message: str) -> None:
        """Modal error with OK; the pause menu hides behind it and comes back after."""
        self.pause_menu.visible = False
        self.error_dialog.show(message, on_close=self._after_dialog)

    def confirm(self, message: str, on_yes: Action) -> None:
        """Ask a Yes/No question and run on_yes if the player agrees."""
        self.confirm_dialog.show(message, on_yes, on_close=self._after_dialog)

    def confirm_exit(self, message: str, on_exit: Action) -> None:
        """Ask before leaving when the progress could not be saved."""
        self.pause_menu.visible = False
        self.confirm(message, on_exit)

    def close_dialog(self) -> None:
        if self.error_dialog.visible:
            self.error_dialog.close()
        if self.confirm_dialog.visible:
            self.confirm_dialog.close()

    def _after_dialog(self) -> None:
        self.pause_menu.visible = self._menu_open

    def show_pause(self, visible: bool) -> None:
        """Open or close the pause menu; closing also closes its sub-menus."""
        self._menu_open = visible
        self.pause_menu.visible = visible
        self.settings_menu.visible = False
        self.help_menu.visible = False
        self.save_menu.visible = False
        self.load_menu.visible = False
        self.hud.set_menu_open(visible)
        self._set_enabled(not visible and self._state.playing)