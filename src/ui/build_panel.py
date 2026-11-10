from arcade.gui import UIBoxLayout, UIFlatButton, UILabel
from arcade.types import Color

from src.game.state import RESOURCE_NAMES
from src.ui.theme import (
    BORDER_COLOR,
    FONT_NAME,
    FONT_SIZE,
    ICON_SIZE,
    PANEL_COLOR,
    TEXT_COLOR,
    button_style,
    tinted_style,
)
from src.world.buildings import BUILDING_TYPES

CATEGORIES = {
    "Видобуток": ["drill_1"],
    "Ендгейм": ["megastructure"],
}
CATEGORY_WIDTH = 120
CATEGORY_HEIGHT = 32
INFO_DEFAULT = "Оберіть споруду"


def spec_text(spec):
    cost = ", ".join(
        f"{amount} {RESOURCE_NAMES[resource]}" for resource, amount in spec.cost.items()
    )
    return f"{spec.name} ({cost})"


def icon_text(spec, selected):
    letter = spec.name[0]
    return f"[{letter}]" if selected else letter


class BuildPanel:
    def __init__(self, on_select):
        self._buttons = {}
        self._category_buttons = {}
        self.category = next(iter(CATEGORIES))

        self.info = UILabel(
            text=INFO_DEFAULT, font_name=FONT_NAME, font_size=FONT_SIZE, text_color=TEXT_COLOR
        )

        categories = UIBoxLayout(vertical=True, space_between=4)
        for name in CATEGORIES:
            button = UIFlatButton(
                text=name, width=CATEGORY_WIDTH, height=CATEGORY_HEIGHT, style=button_style()
            )
            button.event("on_click")(self._make_category_handler(name))
            self._category_buttons[name] = button
            categories.add(button)

        for kinds in CATEGORIES.values():
            for kind in kinds:
                spec = BUILDING_TYPES[kind]
                button = UIFlatButton(
                    text=icon_text(spec, False),
                    width=ICON_SIZE,
                    height=ICON_SIZE,
                    style=tinted_style(Color(*spec.color)),
                )
                button.event("on_click")(self._make_select_handler(on_select, kind))
                self._buttons[kind] = button

        self.icons = UIBoxLayout(vertical=False, space_between=6)

        body = UIBoxLayout(vertical=False, space_between=8)
        body.add(categories)
        body.add(self.icons)

        self.panel = UIBoxLayout(vertical=True, space_between=8)
        self.panel.add(body)
        self.panel.add(self.info)
        self.panel.with_padding(all=8)
        self.panel.with_background(color=PANEL_COLOR)
        self.panel.with_border(color=BORDER_COLOR, width=2)
        self.panel.visible = False

        self._show_category(self.category)

    @staticmethod
    def _make_select_handler(on_select, kind):
        def handler(event):
            on_select(kind)

        return handler

    def _make_category_handler(self, name):
        def handler(event):
            self._show_category(name)

        return handler

    def _show_category(self, name):
        self.category = name
        self.icons.clear()
        for kind in CATEGORIES[name]:
            self.icons.add(self._buttons[kind])
        for category, button in self._category_buttons.items():
            button.text = ("> " if category == name else "") + category

    @property
    def visible(self):
        return self.panel.visible

    @visible.setter
    def visible(self, value):
        self.panel.visible = value

    def set_selected(self, selected_kind):
        for kind, button in self._buttons.items():
            button.text = icon_text(BUILDING_TYPES[kind], kind == selected_kind)
        if selected_kind is None:
            self.info.text = INFO_DEFAULT
        else:
            self.info.text = spec_text(BUILDING_TYPES[selected_kind])

    def set_enabled(self, enabled):
        for button in (*self._buttons.values(), *self._category_buttons.values()):
            button.disabled = not enabled