import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UIFlatButton, UILabel

from src.game.state import MAX_THREAT, RESOURCE_NAMES
from src.ui.theme import (
    BORDER_COLOR,
    FONT_NAME,
    FONT_SIZE,
    FONT_SIZE_BIG,
    PANEL_COLOR,
    TEXT_COLOR,
    button_style,
)

PANEL_PADDING = 10
MESSAGES = {"won": "ПЕРЕМОГА", "lost": "ПОРАЗКА"}
NOTICE_TIME = 2.0


class Hud:
    def __init__(self, state, on_restart):
        self.state = state
        self.show_fps = False

        self.resources = UILabel(text="", font_name=FONT_NAME, font_size=FONT_SIZE, text_color=TEXT_COLOR)
        self.time = UILabel(text="", font_name=FONT_NAME, font_size=FONT_SIZE, text_color=TEXT_COLOR)
        self.threat = UILabel(text="", font_name=FONT_NAME, font_size=FONT_SIZE, text_color=TEXT_COLOR)
        self.stats_panel = UIBoxLayout(
            vertical=True,
            space_between=4,
            children=[self.resources, self.time, self.threat],
        )
        self.stats_panel.with_padding(all=PANEL_PADDING)
        self.stats_panel.with_background(color=PANEL_COLOR)
        self.stats_panel.with_border(color=BORDER_COLOR, width=2)

        self.message = UILabel(text="", font_name=FONT_NAME, font_size=FONT_SIZE_BIG, text_color=TEXT_COLOR)
        self.restart_button = UIFlatButton(
            text="Заново", width=200, height=40, style=button_style()
        )
        self.restart_button.event("on_click")(lambda event: on_restart())

        self.message_panel = UIBoxLayout(
            vertical=True,
            space_between=20,
            children=[self.message, self.restart_button],
        )
        self.message_panel.with_padding(all=30)
        self.message_panel.with_background(color=PANEL_COLOR)
        self.message_panel.with_border(color=BORDER_COLOR, width=2)
        self.message_panel.visible = False

        self.fps = UILabel(text="", font_name=FONT_NAME, font_size=FONT_SIZE, text_color=arcade.color.LIGHT_GREEN)
        self.notice = UILabel(text="", font_name=FONT_NAME, font_size=FONT_SIZE, text_color=arcade.color.ORANGE)
        self._notice_left = 0.0

        self.root = UIAnchorLayout()
        self.root.add(self.stats_panel, anchor_x="left", anchor_y="top", align_x=20, align_y=-20)
        self.root.add(self.message_panel, anchor_x="center", anchor_y="center")
        self.root.add(self.fps, anchor_x="right", anchor_y="top", align_x=-20, align_y=-20)
        self.root.add(self.notice, anchor_x="center", anchor_y="bottom", align_y=20)

    def toggle_fps(self):
        self.show_fps = not self.show_fps

    def update(self, fps, delta_time):
        if self._notice_left > 0:
            self._notice_left -= delta_time
            if self._notice_left <= 0:
                self._set(self.notice, "")
        resources = "   ".join(
            f"{RESOURCE_NAMES[kind]}: {amount}"
            for kind, amount in self.state.resources.items()
        )
        self._set(self.resources, resources)
        self._set(self.time, f"Час: {self.state.elapsed:.0f}")
        self._set(self.threat, f"Загроза: {self.state.threat / MAX_THREAT:.0%}")

        message = MESSAGES.get(self.state.status, "")
        self._set(self.message, message)
        self.message_panel.visible = bool(message)

        self._set(self.fps, f"FPS: {fps:.0f}" if self.show_fps else "")

    @staticmethod
    def _set(label, text):
        if label.text != text:
            label.text = text

    def notify(self, text):
        self._set(self.notice, text)
        self._notice_left = NOTICE_TIME