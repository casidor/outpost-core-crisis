from functools import partial

from arcade.gui import UIBoxLayout

from src.ui import sprites
from src.ui.building_renderer import SPRITE_KINDS
from src.ui.names import building_name, format_cost
from src.ui.theme import ICON_SIZE
from src.ui.widgets import Button, Label, Panel
from src.world.buildings import BUILDING_TYPES

CATEGORIES = {
    "Видобуток": ["drill_1"],
    "Обробка": ["smelter", "wire_mill", "assembler", "quantum_lab"],
    "Енергія": ["node", "geothermal"],
    "Захист": ["pulse", "shield", "repair_station"],
    "Ендгейм": ["megastructure"],
}
CATEGORY_WIDTH = 120
CATEGORY_HEIGHT = 32
INFO_DEFAULT = "Оберіть споруду"


def spec_text(spec):
    return f"{building_name(spec.kind)} ({format_cost(spec.cost)})"


def icon_button(spec, handler):
    return Button(
        "",
        handler,
        ICON_SIZE,
        ICON_SIZE,
        image=sprites.building(SPRITE_KINDS.get(spec.kind, spec.kind), 0),
        tooltip=spec_text(spec),
    )


class BuildPanel:
    def __init__(self, on_select):
        self.info = Label(INFO_DEFAULT)

        self._category_buttons = {
            name: Button(name, partial(self._show_category, name), CATEGORY_WIDTH, CATEGORY_HEIGHT)
            for name in CATEGORIES
        }
        self._buttons = {
            kind: icon_button(BUILDING_TYPES[kind], partial(on_select, kind))
            for kinds in CATEGORIES.values()
            for kind in kinds
        }

        categories = UIBoxLayout(
            vertical=True, space_between=4, children=self._category_buttons.values()
        )
        self.icons = UIBoxLayout(vertical=False, space_between=6)
        body = UIBoxLayout(vertical=False, space_between=8, children=[categories, self.icons])

        self.panel = Panel([body, self.info], space=8, accent="orange")
        self.panel.visible = False

        self.category = next(iter(CATEGORIES))
        self._show_category(self.category)

    def _show_category(self, name):
        self.category = name
        self.icons.clear()
        for kind in CATEGORIES[name]:
            self.icons.add(self._buttons[kind])
        for category, button in self._category_buttons.items():
            button.selected = category == name

    def set_selected(self, selected_kind):
        for kind, button in self._buttons.items():
            button.selected = kind == selected_kind
        if selected_kind is None:
            self.info.set_text(INFO_DEFAULT)
        else:
            self.info.set_text(spec_text(BUILDING_TYPES[selected_kind]))

    def set_enabled(self, enabled):
        for button in (*self._buttons.values(), *self._category_buttons.values()):
            button.disabled = not enabled
