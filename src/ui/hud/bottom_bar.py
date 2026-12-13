"""Bottom bar: section buttons that open the build, energy and production panels,
plus the heat, help and menu buttons."""

from collections.abc import Callable
from functools import partial

import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.game.network import NetworkSystem
from src.game.state import GameState
from src.input.keymap import action_tooltip
from src.ui.graphics import ui_atlas
from src.ui.hud.build_panel import BuildPanel
from src.ui.hud.energy_panel import EnergyPanel
from src.ui.hud.production_panel import ProductionPanel, TargetHandler
from src.ui.theme import BAR_HEIGHT, BLUE, DIM_TEXT_COLOR, GOLD, ORANGE, RED, px
from src.ui.widgets import Bar, Button

BAR_BUTTON_WIDTH = 160
BAR_BUTTON_HEIGHT = 28
TOGGLE_WIDTH = 32
BAR_MARGIN = 4
BAR_SPACE = 4
PANEL_GAP = 4

SECTIONS = {
    "build": ("Будівництво", "hammer", ORANGE, "orange"),
    "energy": ("Енергія", "bolt", BLUE, "blue"),
    "production": ("Виробництво", "gear", GOLD, "gold"),
}


def heat_icon(enabled: bool) -> arcade.Texture:
    return ui_atlas.icon("heat", RED if enabled else DIM_TEXT_COLOR)


class BottomBar:
    """The bar itself and its three panels; at most one panel is open at a time."""

    def __init__(
        self,
        on_select: Callable[[str], None],
        on_clear: Callable[[], None],
        on_toggle_heat: Callable[[], bool],
        on_menu: Callable[[], None],
        on_help: Callable[[], None],
        show_heat: bool,
        network: NetworkSystem,
        state: GameState,
        on_set_target: TargetHandler,
    ) -> None:
        self._on_toggle_heat = on_toggle_heat
        self.build_panel = BuildPanel(on_select, on_clear, state.stock)
        self.energy_panel = EnergyPanel(network)
        self.production_panel = ProductionPanel(state, on_set_target)

        self._panels = {
            "build": self.build_panel.panel,
            "energy": self.energy_panel.panel,
            "production": self.production_panel.panel,
        }
        self._section_buttons = {
            name: Button(
                text,
                partial(self.toggle, name),
                BAR_BUTTON_WIDTH,
                BAR_BUTTON_HEIGHT,
                tooltip=action_tooltip(text, name),
                accent=accent,
                image=ui_atlas.icon(icon, color),
            )
            for name, (text, icon, color, accent) in SECTIONS.items()
        }
        self.heat_button = Button(
            "",
            self.toggle_heat,
            TOGGLE_WIDTH,
            BAR_BUTTON_HEIGHT,
            tooltip=action_tooltip("Тепло", "heat"),
            image=heat_icon(show_heat),
        )
        self.heat_button.selected = show_heat
        self.help_button = Button(
            "?", on_help, TOGGLE_WIDTH, BAR_BUTTON_HEIGHT, tooltip=action_tooltip("Довідка", "help")
        )
        self.menu_button = Button(
            "Меню",
            on_menu,
            BAR_BUTTON_WIDTH,
            BAR_BUTTON_HEIGHT,
            tooltip=action_tooltip("Меню", "escape"),
            image=ui_atlas.icon("menu", DIM_TEXT_COLOR),
        )

        left = UIBoxLayout(
            vertical=False, space_between=px(BAR_SPACE), children=self._section_buttons.values()
        )
        right = UIBoxLayout(
            vertical=False, space_between=px(BAR_SPACE), children=[self.heat_button, self.help_button, self.menu_button]
        )

        self.strip = Bar(BAR_HEIGHT)
        self.strip.add(left, anchor_x="left", anchor_y="center", align_x=px(BAR_MARGIN))
        self.strip.add(right, anchor_x="right", anchor_y="center", align_x=-px(BAR_MARGIN))

        self.root = UIAnchorLayout()
        self.root.add(self.strip, anchor_x="center", anchor_y="bottom")
        for panel in self._panels.values():
            self.root.add(
                panel,
                anchor_x="left",
                anchor_y="bottom",
                align_x=px(BAR_MARGIN),
                align_y=px(BAR_HEIGHT) + px(PANEL_GAP),
            )

    def toggle(self, section: str) -> None:
        """Open section and close the others, or close it if it is already open."""
        for name, panel in self._panels.items():
            panel.visible = (name == section) and not panel.visible
            self._section_buttons[name].selected = panel.visible

    @property
    def panel_open(self) -> bool:
        return any(panel.visible for panel in self._panels.values())

    def close_panels(self) -> None:
        for name, panel in self._panels.items():
            panel.visible = False
            self._section_buttons[name].selected = False

    def update(self) -> None:
        self.energy_panel.update()
        self.build_panel.update()
        self.production_panel.update()

    def toggle_heat(self) -> None:
        """Switch the heat overlay and update the button to match."""
        enabled = self._on_toggle_heat()
        self.heat_button.selected = enabled
        self.heat_button.image = heat_icon(enabled)
        self.heat_button.trigger_render()

    def set_selected(self, kind: str | None) -> None:
        self.build_panel.set_selected(kind)

    def set_enabled(self, enabled: bool) -> None:
        for button in (*self._section_buttons.values(), self.heat_button, self.menu_button):
            button.disabled = not enabled
        self.build_panel.set_enabled(enabled)
        self.production_panel.set_enabled(enabled)
