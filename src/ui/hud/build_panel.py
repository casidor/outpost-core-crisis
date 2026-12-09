"""Build panel: category tabs, a slot per building and a card with cost and text."""

from collections.abc import Callable, Mapping
from functools import partial

from arcade.gui import UIAnchorLayout, UIBoxLayout, UIImage, UISpace, UIWidget

from src.game.stock import Stock
from src.ui.graphics import sprites, ui_atlas
from src.ui.graphics.sprite_layout import ITEM_SIZE
from src.ui.names import building_description, building_name
from src.ui.render.building_renderer import SPRITE_KINDS
from src.ui.theme import (
    BLUE,
    DIM_TEXT_COLOR,
    FONT_SIZE,
    ORANGE,
    RED,
    TEXT_COLOR,
    px,
    tex_scale,
    tx,
)
from src.ui.widgets import Button, Label, Panel
from src.world.buildings import BUILDING_TYPES, ProcessorSpec

CATEGORIES = {
    "Видобуток": ["drill_1"],
    "Обробка": ["smelter", "wire_mill", "assembler", "quantum_lab"],
    "Енергія": ["node", "coal_generator", "solar_panel", "geothermal"],
    "Захист": ["pulse", "shield", "repair_station"],
    "Ендгейм": ["megastructure"],
}
WIDTH = 340
GAP = 4
CATEGORY_HEIGHT = 26
CATEGORY_CHAR_WIDTH = 8
CATEGORY_PADDING = 14
SLOT_SIZE = 76
CARD_HEIGHT = 150
SMALL_FONT = FONT_SIZE - 2
TITLE_SIZE = FONT_SIZE + 3
ICON = 18


def category_width(name: str) -> int:
    return len(name) * CATEGORY_CHAR_WIDTH + CATEGORY_PADDING


def amounts_row(
    amounts: Mapping[str, int], stock: Stock | None = None
) -> list[UIWidget]:
    """Icon and amount per resource; amounts the stock cannot pay are red."""
    children: list[UIWidget] = []
    for kind, amount in amounts.items():
        lacking = stock is not None and stock.get(kind) < amount
        children.append(UIImage(texture=sprites.item(kind), width=tx(ITEM_SIZE), height=tx(ITEM_SIZE)))
        children.append(Label(str(amount), color=RED if lacking else TEXT_COLOR))
    return children


class BuildPanel:
    """Pick a building to place; the card shows the selected or first one of a tab."""

    def __init__(
        self,
        on_select: Callable[[str], None],
        on_clear: Callable[[], None],
        stock: Stock,
    ) -> None:
        self.stock = stock
        self._on_clear = on_clear
        self._selected: str | None = None
        self._card_key: tuple[str, tuple[bool, ...]] | None = None

        self._category_buttons = {
            name: Button(
                name,
                partial(self._show_category, name),
                category_width(name),
                CATEGORY_HEIGHT,
                size=SMALL_FONT,
            )
            for name in CATEGORIES
        }
        self._buttons = {
            kind: Button(
                "",
                partial(on_select, kind),
                SLOT_SIZE,
                SLOT_SIZE,
                tooltip=building_name(kind),
                image=sprites.building_icon(SPRITE_KINDS.get(kind, kind), 2 * tex_scale()),
            )
            for kinds in CATEGORIES.values()
            for kind in kinds
        }

        categories = UIBoxLayout(
            vertical=False, space_between=px(2), children=self._category_buttons.values()
        )
        self.slots = UIBoxLayout(vertical=False, space_between=px(GAP))
        self.card = UIBoxLayout(vertical=True, space_between=px(6), align="left")
        card_area = UIAnchorLayout(width=px(WIDTH), height=px(CARD_HEIGHT), size_hint=None)
        card_area.add(self.card, anchor_x="left", anchor_y="top")

        self.panel = Panel(
            [UISpace(width=px(WIDTH), height=0), categories, self.slots, card_area],
            space=8,
            align="left",
            accent="orange",
        )
        self.panel.visible = False

        self.category = next(iter(CATEGORIES))
        self._show_category(self.category)

    def _show_category(self, name: str) -> None:
        """Switch tab; a selected building from another tab is deselected."""
        self.category = name
        if self._selected is not None and self._selected not in CATEGORIES[name]:
            self._on_clear()
        self.slots.clear()
        for kind in CATEGORIES[name]:
            self.slots.add(self._buttons[kind])
        for category, button in self._category_buttons.items():
            button.selected = category == name
        self._show_card(self.shown_kind)

    @property
    def shown_kind(self) -> str:
        """Building shown on the card: the selected one, else the first of the tab."""
        return self._selected or CATEGORIES[self.category][0]

    def update(self) -> None:
        if self.panel.visible:
            self._show_card(self.shown_kind)

    def _show_card(self, kind: str) -> None:
        """Rebuild the card only when the building or what is affordable changes."""
        cost = BUILDING_TYPES[kind].cost
        lacking = tuple(self.stock.get(resource) < amount for resource, amount in cost.items())
        key = (kind, lacking)
        if key == self._card_key:
            return
        self._card_key = key
        self.card.clear()
        spec = BUILDING_TYPES[kind]
        self.card.add(Label(building_name(kind), color=ORANGE, size=TITLE_SIZE))

        stats = amounts_row(spec.cost, self.stock)
        if spec.power_use > 0:
            stats += self._power(f"−{spec.power_use:g}")
        if spec.power_output > 0:
            stats += self._power(f"+{spec.power_output:g}")
        if stats:
            self.card.add(UIBoxLayout(vertical=False, space_between=px(GAP), children=stats))

        description = building_description(kind)
        if description:
            self.card.add(Label(description, color=DIM_TEXT_COLOR, width=WIDTH, multiline=True))

        if isinstance(spec, ProcessorSpec):
            recipe = [
                *amounts_row(spec.inputs),
                Label("→", color=DIM_TEXT_COLOR),
                *amounts_row(spec.outputs),
                Label(f"за {spec.duration:g} с", color=DIM_TEXT_COLOR),
            ]
            self.card.add(UIBoxLayout(vertical=False, space_between=px(GAP), children=recipe))

    @staticmethod
    def _power(text: str) -> list[UIWidget]:
        return [
            UISpace(width=px(8), height=0),
            UIImage(texture=ui_atlas.icon("bolt", BLUE), width=tx(ICON), height=tx(ICON)),
            Label(text),
        ]

    def set_selected(self, selected_kind: str | None) -> None:
        self._selected = selected_kind
        for kind, button in self._buttons.items():
            button.selected = kind == selected_kind
        self._show_card(self.shown_kind)

    def set_enabled(self, enabled: bool) -> None:
        for button in (*self._buttons.values(), *self._category_buttons.values()):
            button.disabled = not enabled
