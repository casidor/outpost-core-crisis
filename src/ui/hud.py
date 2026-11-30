from functools import partial

import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.game.clock import SPEEDS
from src.game.state import MAX_THREAT, Status
from src.ui import ui_atlas
from src.ui.names import resource_name
from src.ui.theme import BAR_HEIGHT, FONT_SIZE_BIG, TEXT_COLOR
from src.ui.widgets import Button, Label, Panel
from src.world.resources import RESOURCES

EDGE = 4
FPS_OFFSET = 110
NOTICE_OFFSET = 10
MESSAGES = {Status.WON: "ПЕРЕМОГА", Status.LOST: "ПОРАЗКА"}
NOTICE_TIME = 2.0
RESTART_WIDTH = 200
RESTART_HEIGHT = 40
DEFICIT_COLOR = arcade.color.SALMON
TIME_BUTTON_SIZE = 28
TIME_SPACE = 4


class Hud:
    def __init__(
        self, state, clock, network, settings, on_restart, on_toggle_pause, on_set_speed
    ):
        self.state = state
        self.clock = clock
        self.network = network
        self._energy_deficit = None
        self.settings = settings

        self.resource_labels: dict[str, Label] = {}
        self.energy = Label()
        self.resources_panel = Panel([Label("Ресурси"), self.energy], accent="gold")

        self.threat = Label()
        self.time = Label()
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
        time_controls = UIBoxLayout(
            vertical=False,
            space_between=TIME_SPACE,
            children=[self.pause_button, *self.speed_buttons.values()],
        )
        self.status_panel = Panel(
            [Label("Стан"), self.threat, self.time, time_controls], accent="violet"
        )

        self.message = Label(size=FONT_SIZE_BIG)
        self.restart_button = Button("Заново", on_restart, RESTART_WIDTH, RESTART_HEIGHT)
        self.message_panel = Panel(
            [self.message, self.restart_button], space=20, padding=30
        )
        self.message_panel.visible = False

        self.fps = Label(color=arcade.color.LIGHT_GREEN)
        self.notice = Label(color=arcade.color.ORANGE)
        self._notice_left = 0.0

        self.root = UIAnchorLayout()
        self.root.add(self.resources_panel, anchor_x="left", anchor_y="top", align_x=EDGE, align_y=-EDGE)
        self.root.add(self.status_panel, anchor_x="right", anchor_y="top", align_x=-EDGE, align_y=-EDGE)
        self.root.add(self.message_panel, anchor_x="center", anchor_y="center")
        self.root.add(self.fps, anchor_x="right", anchor_y="top", align_x=-EDGE, align_y=-FPS_OFFSET)
        self.root.add(
            self.notice, anchor_x="center", anchor_y="bottom", align_y=BAR_HEIGHT + NOTICE_OFFSET
        )

    def toggle_fps(self):
        self.settings.show_fps = not self.settings.show_fps
        self.settings.save()

    def update(self, fps, delta_time):
        if self._notice_left > 0:
            self._notice_left -= delta_time
            if self._notice_left <= 0:
                self.notice.set_text("")
        self._update_resources()
        self.time.set_text(f"Час: {self.state.elapsed:.0f}")
        threat = self.state.threat / MAX_THREAT
        self.threat.set_text(f"Загроза: {threat:.0%} (+{self.state.threat_rate:.2f}%/с)")

        message = MESSAGES.get(self.state.status, "")
        self.message.set_text(message)
        self.message_panel.visible = bool(message)

        self.fps.set_text(f"FPS: {fps:.0f}" if self.settings.show_fps else "")
        self._update_time_controls()
        self._update_energy()

    def _update_resources(self):
        resources = self.state.stock.amounts
        for kind in RESOURCES:
            if kind not in resources:
                continue
            label = self.resource_labels.get(kind)
            if label is None:
                label = self._add_resource_label(kind)
            label.set_text(f"{resource_name(kind)}: {resources[kind]}")

    def _add_resource_label(self, kind):
        label = Label()
        self.resource_labels[kind] = label
        order = [known for known in RESOURCES if known in self.resource_labels]
        self.resources_panel.add(label, index=1 + order.index(kind))
        return label

    def _update_energy(self):
        networks = self.network.networks
        produced = sum(network.produced for network in networks)
        consumed = sum(network.consumed for network in networks)
        self.energy.set_text(f"Енергія: {produced:g} / {consumed:g}")
        deficit = any(network.supply < 1 for network in networks)
        if deficit != self._energy_deficit:
            self._energy_deficit = deficit
            self.energy.update_font(font_color=DEFICIT_COLOR if deficit else TEXT_COLOR)

    def _update_time_controls(self):
        clock = self.clock
        self.pause_button.selected = clock.paused
        for speed, button in self.speed_buttons.items():
            button.selected = not clock.paused and clock.speed == speed

    def set_enabled(self, enabled):
        for button in (self.pause_button, *self.speed_buttons.values()):
            button.disabled = not enabled

    def notify(self, text, duration=NOTICE_TIME):
        self.notice.set_text(text)
        self._notice_left = duration
