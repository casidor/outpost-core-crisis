"""HUD: resources, energy, threat, game speed, current goal, notices and the end screen."""

from collections.abc import Callable, Sequence
from functools import partial

import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UIImage

from src.balance import Endgame
from src.game.clock import SPEEDS, Clock
from src.game.director.director import find_megastructure
from src.game.goals import current_goal
from src.game.network import NetworkSystem
from src.game.state import MAX_THREAT, GameState, Status
from src.settings import Settings
from src.ui.graphics import sprites, ui_atlas
from src.ui.graphics.sprite_layout import ITEM_SIZE
from src.ui.names import goal_text, resource_name
from src.ui.theme import (
    ACCENTS,
    BLUE,
    DIM_TEXT_COLOR,
    FONT_SIZE,
    FONT_SIZE_BIG,
    GOLD,
    RED,
    TEXT_COLOR,
    VIOLET,
    px,
    tx,
)
from src.ui.widgets import Button, Divider, Label, Meter, Panel, Title
from src.world.buildings import Megastructure
from src.world.resources import RESOURCES

EDGE = 4
GAP = 4
STATUS_SPACE = 8
RESOURCES_WIDTH = 170
STATUS_WIDTH = 220
ROW_HEIGHT = ITEM_SIZE + 2
HEADER_HEIGHT = 22
COLLAPSE_SIZE = 22
ENERGY_METER_WIDTH = 74
METER_HEIGHT = 10
SMALL_FONT = FONT_SIZE - 2
GOAL_HEIGHT = 38
NOTICE_TIME = 2.0
OUTCOMES = {
    Status.WON: ("ПЕРЕМОГА", "Мегаструктуру завершено", GOLD, "gold"),
    Status.LOST: ("ПОРАЗКА", "Командний центр зруйновано", RED, None),
}
RESTART_WIDTH = 200
RESTART_HEIGHT = 40
TIME_BUTTON_SIZE = 28

SAVE_ICON_SIZE = 18
SAVE_ICON_TIME = 1.5
SYNC_MARKS = tuple(stage / Endgame.STAGES for stage in range(1, Endgame.STAGES))


def clock_text(seconds: float) -> str:
    """Game time as MM:SS."""
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes:02d}:{seconds:02d}"


class ResourceRow:
    """Icon, amount on the way (+N) and amount in stock for one resource."""

    def __init__(self, kind: str) -> None:
        self.amount = Label("0")
        self.pending = Label("", color=DIM_TEXT_COLOR, size=SMALL_FONT)
        left = UIBoxLayout(
            vertical=False,
            space_between=px(GAP),
            children=[UIImage(texture=sprites.item(kind), width=tx(ITEM_SIZE), height=tx(ITEM_SIZE)), self.pending],
        )
        self.row = UIAnchorLayout(width=px(RESOURCES_WIDTH), height=px(ROW_HEIGHT), size_hint=None)
        self.row.add(left, anchor_x="left")
        self.row.add(self.amount, anchor_x="right")
        self.tooltip = resource_name(kind)

    def update(self, amount: int, pending: int) -> None:
        self.amount.set_text(str(amount))
        self.pending.set_text(f"+{pending}" if pending else "")


class Hud:
    """Top-left resources, top-right threat and time controls, notices and outcome.

    Resource rows appear the first time a resource is in stock, raw ones above
    a divider and crafted ones below it, in RESOURCES order.
    """

    def __init__(
        self,
        state: GameState,
        clock: Clock,
        network: NetworkSystem,
        settings: Settings,
        on_restart: Callable[[], None],
        on_menu: Callable[[], None],
        on_toggle_pause: Callable[[], None],
        on_set_speed: Callable[[int], None],
    ) -> None:
        self.state = state
        self.clock = clock
        self.network = network
        self.settings = settings
        self._notice_left = 0.0
        self._save_icon_left = 0.0
        self._collapsed = False
        self._shown_status: Status | None = None
        self._menu_open = False

        self._build_resources()
        self._build_status(on_toggle_pause, on_set_speed)

        self.message = Title(" ", size=FONT_SIZE_BIG)
        self.outcome_reason = Label(" ", color=DIM_TEXT_COLOR)
        outcome_buttons = UIBoxLayout(
            vertical=False,
            space_between=px(GAP * 2),
            children=[
                Button("Заново", on_restart, RESTART_WIDTH, RESTART_HEIGHT),
                Button("В меню", on_menu, RESTART_WIDTH, RESTART_HEIGHT),
            ],
        )
        self.message_panel = Panel(
            [self.message, self.outcome_reason, outcome_buttons], space=20, padding=30
        )
        self.message_panel.visible = False

        self.notice = Label(" ")
        self.notice_panel = Panel([self.notice], padding=10, accent="orange")
        self.notice_panel.visible = False

        self.fps = Label(color=arcade.color.LIGHT_GREEN)

        self.root = UIAnchorLayout()
        edge = px(EDGE)
        self.root.add(self.resources_panel, anchor_x="left", anchor_y="top", align_x=edge, align_y=-edge)
        right = UIBoxLayout(
            vertical=True, align="right", space_between=px(GAP), children=[self.status_panel, self.fps]
        )
        self.root.add(right, anchor_x="right", anchor_y="top", align_x=-edge, align_y=-edge)
        self.root.add(self.notice_panel, anchor_x="center", anchor_y="top", align_y=-edge)
        self.root.add(self.message_panel, anchor_x="center", anchor_y="center")

    def _build_resources(self) -> None:
        self.collapse_button = Button(
            "",
            self.toggle_collapsed,
            COLLAPSE_SIZE,
            COLLAPSE_SIZE,
            tooltip="Згорнути",
            image=ui_atlas.icon("collapse", DIM_TEXT_COLOR),
        )
        header = UIAnchorLayout(width=px(RESOURCES_WIDTH), height=px(HEADER_HEIGHT), size_hint=None)
        header.add(Label("Ресурси", color=GOLD), anchor_x="left")
        header.add(self.collapse_button, anchor_x="right")

        self._resource_rows: dict[str, ResourceRow] = {}
        self.raw_rows = UIBoxLayout(vertical=True, space_between=0)
        self.processed_rows = UIBoxLayout(vertical=True, space_between=0)
        self.divider = Divider(RESOURCES_WIDTH)

        self.energy_meter = Meter(ENERGY_METER_WIDTH, METER_HEIGHT, BLUE)
        self.energy_text = Label("", size=SMALL_FONT)
        self.energy_icon = UIImage(texture=ui_atlas.icon("bolt", BLUE), width=tx(18), height=tx(18))
        energy = UIBoxLayout(
            vertical=False,
            space_between=px(GAP),
            children=[self.energy_icon, self.energy_meter],
        )
        energy_row = UIAnchorLayout(width=px(RESOURCES_WIDTH), height=px(HEADER_HEIGHT), size_hint=None)
        energy_row.add(energy, anchor_x="left")
        energy_row.add(self.energy_text, anchor_x="right")

        self.body = UIBoxLayout(
            vertical=True,
            space_between=px(GAP),
            children=[self.raw_rows, self.processed_rows, energy_row],
        )
        self.resources_panel = Panel([header, self.body], space=GAP, accent="gold")

    def _build_status(
        self, on_toggle_pause: Callable[[], None], on_set_speed: Callable[[int], None]
    ) -> None:
        self.threat_value = Label("")
        self.threat_rate = Label("", color=DIM_TEXT_COLOR, size=SMALL_FONT)
        values = UIBoxLayout(
            vertical=False, space_between=px(8), children=[self.threat_rate, self.threat_value]
        )
        header = UIAnchorLayout(width=px(STATUS_WIDTH), height=px(HEADER_HEIGHT), size_hint=None)
        self.status_title = Label("Загроза", color=VIOLET)
        self._status_accent = "violet"
        header.add(self.status_title, anchor_x="left")
        header.add(values, anchor_x="right")
        self.threat_meter = Meter(STATUS_WIDTH, METER_HEIGHT, VIOLET)

        self.pause_button = Button(
            "",
            on_toggle_pause,
            TIME_BUTTON_SIZE,
            TIME_BUTTON_SIZE,
            tooltip="Пауза (Space)",
            accent="violet",
            image=ui_atlas.icon("pause", TEXT_COLOR),
        )
        self.speed_buttons = {
            speed: Button(
                "",
                partial(on_set_speed, speed),
                TIME_BUTTON_SIZE,
                TIME_BUTTON_SIZE,
                tooltip=f"Швидкість ×{multiplier:g} ({speed})",
                accent="violet",
                image=ui_atlas.icon(f"speed{speed}", TEXT_COLOR),
            )
            for speed, multiplier in SPEEDS.items()
        }
        controls = UIBoxLayout(
            vertical=False,
            space_between=px(GAP),
            children=[self.pause_button, *self.speed_buttons.values()],
        )
        self.time = Label("", color=DIM_TEXT_COLOR)
        self.save_icon = UIImage(
            texture=ui_atlas.icon("save", DIM_TEXT_COLOR),
            width=tx(SAVE_ICON_SIZE),
            height=tx(SAVE_ICON_SIZE),
        )
        self.save_icon.visible = False
        clock_box = UIBoxLayout(
            vertical=False, space_between=px(GAP), children=[self.save_icon, self.time]
        )
        time_row = UIAnchorLayout(width=px(STATUS_WIDTH), height=px(TIME_BUTTON_SIZE), size_hint=None)
        time_row.add(controls, anchor_x="left")
        time_row.add(clock_box, anchor_x="right")

        self.goal_title = Label("Мета", color=GOLD, size=SMALL_FONT)
        self.goal_text = Label("", color=TEXT_COLOR, size=SMALL_FONT)
        goal_box = UIBoxLayout(
            vertical=True, align="left", space_between=px(2), children=[self.goal_title, self.goal_text]
        )
        goal_row = UIAnchorLayout(
            width=px(STATUS_WIDTH), height=px(GOAL_HEIGHT), size_hint=None
        )
        goal_row.add(goal_box, anchor_x="left")

        self.status_panel = Panel(
            [header, self.threat_meter, time_row, Divider(STATUS_WIDTH), goal_row],
            space=STATUS_SPACE,
            accent="violet",
        )

    def toggle_fps(self) -> None:
        self.settings.show_fps = not self.settings.show_fps
        self.settings.save()

    def toggle_collapsed(self) -> None:
        """Hide or show the resource list, keeping only the header."""
        self._collapsed = not self._collapsed
        if self._collapsed:
            self.resources_panel.remove(self.body)
        else:
            self.resources_panel.add(self.body)
        self.collapse_button.tooltip = "Розгорнути" if self._collapsed else "Згорнути"

    def show_saved(self) -> None:
        """Flash the save icon next to the clock for SAVE_ICON_TIME seconds."""
        self.save_icon.visible = True
        self._save_icon_left = SAVE_ICON_TIME

    def _update_save_icon(self, delta_time: float) -> None:
        if self._save_icon_left <= 0:
            return
        self._save_icon_left -= delta_time
        if self._save_icon_left <= 0:
            self.save_icon.visible = False

    def update(self, fps: float, delta_time: float) -> None:
        self._update_notice(delta_time)
        self._update_save_icon(delta_time)
        self._update_resources()
        self._update_energy()
        self._update_status()

        self._update_outcome()
        self.fps.set_text(f"FPS: {fps:.0f}" if self.settings.show_fps else "")

    def _update_outcome(self) -> None:
        """Show the win or loss panel, hidden while the pause menu is open."""
        status = self.state.status
        outcome = OUTCOMES.get(status)
        if outcome is not None and status != self._shown_status:
            self._shown_status = status
            title, reason, color, accent = outcome
            self.message.set_text(title)
            self.message.update_font(font_color=color)
            self.outcome_reason.set_text(f"{reason} · {clock_text(self.state.elapsed)}")
            self.message_panel.with_background(texture=ui_atlas.panel(accent))
        self.message_panel.visible = outcome is not None and not self._menu_open

    def set_menu_open(self, menu_open: bool) -> None:
        self._menu_open = menu_open
        self._update_outcome()

    def _update_notice(self, delta_time: float) -> None:
        if self._notice_left <= 0:
            return
        self._notice_left -= delta_time
        if self._notice_left <= 0:
            self.notice_panel.visible = False

    def _update_resources(self) -> None:
        amounts = self.state.stock.amounts
        pending = self.state.production.pending
        for kind, spec in RESOURCES.items():
            if kind not in amounts:
                continue
            row = self._resource_rows.get(kind)
            if row is None:
                row = self._add_resource_row(kind, spec.raw)
            row.update(amounts[kind], pending.get(kind, 0))

    def _add_resource_row(self, kind: str, raw: bool) -> ResourceRow:
        """Insert a row in RESOURCES order; the first crafted row brings the divider."""
        row = ResourceRow(kind)
        self._resource_rows[kind] = row
        group = self.raw_rows if raw else self.processed_rows
        shown = [
            known
            for known, spec in RESOURCES.items()
            if known in self._resource_rows and spec.raw == raw
        ]
        group.add(row.row, index=shown.index(kind))
        if not raw and len(self.processed_rows.children) == 1:
            self.processed_rows.add(self.divider, index=0)
        return row

    def _update_energy(self) -> None:
        networks = self.network.networks
        produced = sum(network.produced for network in networks)
        consumed = sum(network.consumed for network in networks)
        deficit = any(network.supply < 1 for network in networks)
        color = RED if deficit else BLUE
        self.energy_meter.color = color
        self.energy_meter.value = consumed / produced if produced else float(consumed > 0)
        self.energy_icon.texture = ui_atlas.icon("bolt", color)
        self.energy_text.set_text(f"{consumed:g}/{produced:g}")
        self.energy_text.update_font(font_color=RED if deficit else TEXT_COLOR)

    def _update_status(self) -> None:
        """Threat meter, or the megastructure sync meter once the final has begun."""
        mega = find_megastructure(self.state.world) if self.state.director.final else None
        if mega is None:
            self._show_threat()
        else:
            self._show_sync(mega)
        self.time.set_text(clock_text(self.state.elapsed))
        self._update_goal()

    def _update_goal(self) -> None:
        """Goal line: gold "Мета", or red "Терміново" when the base is in danger."""
        goal = current_goal(self.state)
        if goal is None:
            self.goal_text.set_text("Готово")
            return
        title, color = ("Терміново", RED) if goal.urgent else ("Мета", GOLD)
        if self.goal_title.text != title:
            self.goal_title.set_text(title)
            self.goal_title.update_font(font_color=color)
        self.goal_text.set_text(goal_text(goal.kind, goal.stage))

    def _show_threat(self) -> None:
        threat = self.state.threat / MAX_THREAT
        self._set_status("Загроза", "violet", threat, ())
        self.threat_value.set_text(f"{threat:.0%}")
        self.threat_rate.set_text(f"+{self.state.threat_rate:.2f}%/с")

    def _show_sync(self, mega: Megastructure) -> None:
        share = mega.charge / mega.capacity
        self._set_status("Синхронізація", "gold", share, SYNC_MARKS)
        self.threat_value.set_text(f"{share:.0%}")
        self.threat_rate.set_text("")

    def _set_status(
        self, title: str, accent: str, value: float, marks: Sequence[float]
    ) -> None:
        """Retitle and recolour the status panel; accent is a key of ACCENTS."""
        self.status_title.set_text(title)
        color = ACCENTS[accent]
        if accent != self._status_accent:
            self._status_accent = accent
            self.status_title.update_font(font_color=color)
            self.status_panel.with_background(texture=ui_atlas.panel(accent))
        self.threat_meter.color = color
        self.threat_meter.marks = marks
        self.threat_meter.value = value

    def update_controls(self) -> None:
        """Highlight pause or the current speed; runs every frame, unlike update()."""
        clock = self.clock
        self.pause_button.selected = clock.paused
        for speed, button in self.speed_buttons.items():
            button.selected = not clock.paused and clock.speed == speed

    def set_enabled(self, enabled: bool) -> None:
        for button in (self.pause_button, *self.speed_buttons.values(), self.collapse_button):
            button.disabled = not enabled

    def notify(
        self, text: str, duration: float = NOTICE_TIME, accent: str = "orange"
    ) -> None:
        """Show a notice at the top centre for duration seconds."""
        self.notice.set_text(text)
        self.notice_panel.with_background(texture=ui_atlas.panel(accent))
        self.notice_panel.visible = True
        self._notice_left = duration
