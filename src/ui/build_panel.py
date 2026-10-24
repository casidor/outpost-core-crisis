from arcade.gui import UIAnchorLayout, UIBoxLayout, UIFlatButton, UILabel

from src.game.state import RESOURCE_NAMES
from src.ui.theme import BORDER_COLOR, FONT_NAME, FONT_SIZE, PANEL_COLOR, TEXT_COLOR
from src.world.buildings import BUILDING_TYPES
from src.ui.theme import (
    BORDER_COLOR, FONT_NAME, FONT_SIZE, PANEL_COLOR, TEXT_COLOR, button_style,
)

BUTTON_WIDTH = 400
BUTTON_HEIGHT = 40


def button_text(spec, selected):
    cost = ", ".join(
        f"{amount} {RESOURCE_NAMES[resource]}" for resource, amount in spec.cost.items()
    )
    prefix = "> " if selected else ""
    return f"{prefix}{spec.name} ({cost})"


class BuildPanel:
    def __init__(self, on_select):
        self._on_select = on_select
        self._buttons = {}

        self.panel = UIBoxLayout(vertical=True, space_between=6)
        self.panel.add(
            UILabel(text="Будівництво", font_name=FONT_NAME, font_size=FONT_SIZE, text_color=TEXT_COLOR)
        )
        for kind, spec in BUILDING_TYPES.items():
            button = UIFlatButton(
                text=button_text(spec, False),
                width=BUTTON_WIDTH,
                height=BUTTON_HEIGHT,
                style=button_style(),
            )
            button.event("on_click")(self._make_handler(kind))
            self._buttons[kind] = button
            self.panel.add(button)
        self.panel.with_padding(all=10)
        self.panel.with_background(color=PANEL_COLOR)
        self.panel.with_border(color=BORDER_COLOR, width=2)

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="right", anchor_y="center", align_x=-20)

    def _make_handler(self, kind):
        def handler(event):
            self._on_select(kind)

        return handler

    def set_selected(self, selected_kind):
        for kind, button in self._buttons.items():
            button.text = button_text(BUILDING_TYPES[kind], kind == selected_kind)
            