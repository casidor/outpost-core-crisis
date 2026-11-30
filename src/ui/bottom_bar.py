from functools import partial

from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.ui import ui_atlas
from src.ui.build_panel import BuildPanel
from src.ui.energy_panel import EnergyPanel
from src.ui.theme import BAR_HEIGHT, BLUE, DIM_TEXT_COLOR, ORANGE, RED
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
}


def heat_icon(enabled):
    return ui_atlas.icon("heat", RED if enabled else DIM_TEXT_COLOR)


class BottomBar:
    def __init__(self, on_select, on_toggle_heat, on_menu, show_heat, network):
        self._on_toggle_heat = on_toggle_heat
        self.build_panel = BuildPanel(on_select)
        self.energy_panel = EnergyPanel(network)

        self._panels = {
            "build": self.build_panel.panel,
            "energy": self.energy_panel.panel,
        }
        self._section_buttons = {
            name: Button(
                text,
                partial(self._toggle, name),
                BAR_BUTTON_WIDTH,
                BAR_BUTTON_HEIGHT,
                accent=accent,
                image=ui_atlas.icon(icon, color),
            )
            for name, (text, icon, color, accent) in SECTIONS.items()
        }
        self.heat_button = Button(
            "",
            self._toggle_heat,
            TOGGLE_WIDTH,
            BAR_BUTTON_HEIGHT,
            tooltip="Тепло",
            image=heat_icon(show_heat),
        )
        self.heat_button.selected = show_heat
        self.menu_button = Button(
            "Меню",
            on_menu,
            BAR_BUTTON_WIDTH,
            BAR_BUTTON_HEIGHT,
            image=ui_atlas.icon("menu", DIM_TEXT_COLOR),
        )

        left = UIBoxLayout(
            vertical=False, space_between=BAR_SPACE, children=self._section_buttons.values()
        )
        right = UIBoxLayout(
            vertical=False, space_between=BAR_SPACE, children=[self.heat_button, self.menu_button]
        )

        self.strip = Bar(BAR_HEIGHT)
        self.strip.add(left, anchor_x="left", anchor_y="center", align_x=BAR_MARGIN)
        self.strip.add(right, anchor_x="right", anchor_y="center", align_x=-BAR_MARGIN)

        self.root = UIAnchorLayout()
        self.root.add(self.strip, anchor_x="center", anchor_y="bottom")
        for panel in self._panels.values():
            self.root.add(
                panel,
                anchor_x="left",
                anchor_y="bottom",
                align_x=BAR_MARGIN,
                align_y=BAR_HEIGHT + PANEL_GAP,
            )

    def _toggle(self, section):
        for name, panel in self._panels.items():
            panel.visible = (name == section) and not panel.visible
            self._section_buttons[name].selected = panel.visible

    def update(self):
        self.energy_panel.update()

    def _toggle_heat(self):
        enabled = self._on_toggle_heat()
        self.heat_button.selected = enabled
        self.heat_button.image = heat_icon(enabled)
        self.heat_button.trigger_render()

    def set_selected(self, kind):
        self.build_panel.set_selected(kind)

    def set_enabled(self, enabled):
        for button in (*self._section_buttons.values(), self.heat_button, self.menu_button):
            button.disabled = not enabled
        self.build_panel.set_enabled(enabled)
