import arcade
from arcade.gui import UIAnchorLayout

from src.game.state import MAX_THREAT, RESOURCE_NAMES
from src.ui.theme import BAR_HEIGHT, FONT_SIZE_BIG
from src.ui.widgets import Button, Label, Panel

EDGE = 4
FPS_OFFSET = 110
NOTICE_OFFSET = 10
MESSAGES = {"won": "ПЕРЕМОГА", "lost": "ПОРАЗКА"}
NOTICE_TIME = 2.0
RESTART_WIDTH = 200
RESTART_HEIGHT = 40


class Hud:
    def __init__(self, state, on_restart):
        self.state = state
        self.show_fps = False

        self.resource_labels = {kind: Label() for kind in RESOURCE_NAMES}
        self.resources_panel = Panel([Label("Ресурси"), *self.resource_labels.values()])

        self.threat = Label()
        self.time = Label()
        self.status_panel = Panel([Label("Стан"), self.threat, self.time])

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
        self.panels = [self.resources_panel, self.status_panel, self.message_panel]

    def toggle_fps(self):
        self.show_fps = not self.show_fps

    def update(self, fps, delta_time):
        if self._notice_left > 0:
            self._notice_left -= delta_time
            if self._notice_left <= 0:
                self.notice.set_text("")
        for kind, label in self.resource_labels.items():
            amount = self.state.resources.get(kind, 0)
            label.set_text(f"{RESOURCE_NAMES[kind]}: {amount}")
        self.time.set_text(f"Час: {self.state.elapsed:.0f}")
        self.threat.set_text(f"Загроза: {self.state.threat / MAX_THREAT:.0%}")

        message = MESSAGES.get(self.state.status, "")
        self.message.set_text(message)
        self.message_panel.visible = bool(message)

        self.fps.set_text(f"FPS: {fps:.0f}" if self.show_fps else "")

    def notify(self, text):
        self.notice.set_text(text)
        self._notice_left = NOTICE_TIME
