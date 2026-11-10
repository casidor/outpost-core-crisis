import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UIFlatButton, UILabel

from src.game.state import MAX_THREAT, RESOURCE_NAMES
from src.ui.theme import (
    BAR_HEIGHT,
    BORDER_COLOR,
    FONT_NAME,
    FONT_SIZE,
    FONT_SIZE_BIG,
    PANEL_COLOR,
    TEXT_COLOR,
    button_style,
)

PANEL_PADDING = 8
EDGE = 4
MESSAGES = {"won": "ПЕРЕМОГА", "lost": "ПОРАЗКА"}
NOTICE_TIME = 2.0


def _label(text="", color=TEXT_COLOR, size=FONT_SIZE):
    return UILabel(text=text, font_name=FONT_NAME, font_size=size, text_color=color)


def _panel(children, space=4):
    panel = UIBoxLayout(vertical=True, space_between=space, children=children)
    panel.with_padding(all=PANEL_PADDING)
    panel.with_background(color=PANEL_COLOR)
    panel.with_border(color=BORDER_COLOR, width=2)
    return panel


class Hud:
    def __init__(self, state, on_restart):
        self.state = state
        self.show_fps = False

        # ліворуч вгорі: ресурси
        self.resource_labels = {kind: _label() for kind in RESOURCE_NAMES}
        self.resources_panel = _panel(
            [_label("Ресурси"), *self.resource_labels.values()]
        )

        # праворуч вгорі: стан зараження і супутня інфа
        self.threat = _label()
        self.time = _label()
        self.status_panel = _panel([_label("Стан"), self.threat, self.time])

        self.message = _label(size=FONT_SIZE_BIG)
        self.restart_button = UIFlatButton(
            text="Заново", width=200, height=40, style=button_style()
        )
        self.restart_button.event("on_click")(lambda event: on_restart())

        self.message_panel = _panel([self.message, self.restart_button], space=20)
        self.message_panel.with_padding(all=30)
        self.message_panel.visible = False

        self.fps = _label(color=arcade.color.LIGHT_GREEN)
        self.notice = _label(color=arcade.color.ORANGE)
        self._notice_left = 0.0
        self.root = UIAnchorLayout()
        self.root.add(self.resources_panel, anchor_x="left", anchor_y="top", align_x=EDGE, align_y=-EDGE)
        self.root.add(self.status_panel, anchor_x="right", anchor_y="top", align_x=-EDGE, align_y=-EDGE)
        self.root.add(self.message_panel, anchor_x="center", anchor_y="center")
        self.root.add(self.fps, anchor_x="right", anchor_y="top", align_x=-EDGE, align_y=-110)
        self.root.add(
            self.notice, anchor_x="center", anchor_y="bottom", align_y=BAR_HEIGHT + 10
        )
        self.panels = [self.resources_panel, self.status_panel, self.message_panel]

    def toggle_fps(self):
        self.show_fps = not self.show_fps

    def update(self, fps, delta_time):
        if self._notice_left > 0:
            self._notice_left -= delta_time
            if self._notice_left <= 0:
                self._set(self.notice, "")
        for kind, label in self.resource_labels.items():
            amount = self.state.resources.get(kind, 0)
            self._set(label, f"{RESOURCE_NAMES[kind]}: {amount}")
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