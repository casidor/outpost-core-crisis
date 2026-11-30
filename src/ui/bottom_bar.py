from functools import partial

from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.ui.build_panel import BuildPanel
from src.ui.energy_panel import EnergyPanel
from src.ui.theme import BAR_HEIGHT
from src.ui.widgets import Bar, Button, Label, Panel

BAR_BUTTON_WIDTH = 160
BAR_BUTTON_HEIGHT = 26
BAR_MARGIN = 4
BAR_SPACE = 4
PANEL_GAP = 4
VIEW_BUTTON_WIDTH = 200
VIEW_BUTTON_HEIGHT = 32


def grid_text(show_grid):
    return f"Сітка: {'так' if show_grid else 'ні'}"


def heat_text(show_heat):
    return f"Тепло: {'так' if show_heat else 'ні'}"


def bar_button(text, handler, accent="orange"):
    return Button(text, handler, BAR_BUTTON_WIDTH, BAR_BUTTON_HEIGHT, accent=accent)


class BottomBar:
    def __init__(
        self, on_select, on_toggle_grid, on_toggle_heat, on_menu, show_grid, show_heat, network
    ):
        self._on_toggle_grid = on_toggle_grid
        self._on_toggle_heat = on_toggle_heat
        self.build_panel = BuildPanel(on_select)
        self.energy_panel = EnergyPanel(network)

        self.grid_button = Button(
            grid_text(show_grid), self._toggle_grid, VIEW_BUTTON_WIDTH, VIEW_BUTTON_HEIGHT
        )
        self.heat_button = Button(
            heat_text(show_heat), self._toggle_heat, VIEW_BUTTON_WIDTH, VIEW_BUTTON_HEIGHT
        )
        self.view_panel = Panel(
            [Label("Вигляд"), self.grid_button, self.heat_button], space=8
        )
        self.view_panel.visible = False

        self._panels = {
            "build": self.build_panel.panel,
            "energy": self.energy_panel.panel,
            "view": self.view_panel,
        }
        self._section_buttons = {
            "build": bar_button("Будівництво", partial(self._toggle, "build")),
            "energy": bar_button("Енергія", partial(self._toggle, "energy"), "blue"),
            "view": bar_button("Вигляд", partial(self._toggle, "view"), "gold"),
        }
        self.menu_button = bar_button("Меню", on_menu)

        left = UIBoxLayout(
            vertical=False,
            space_between=BAR_SPACE,
            children=[self._section_buttons["build"], self._section_buttons["energy"]],
        )
        right = UIBoxLayout(
            vertical=False,
            space_between=BAR_SPACE,
            children=[self._section_buttons["view"], self.menu_button],
        )

        self.strip = Bar(BAR_HEIGHT)
        self.strip.add(left, anchor_x="left", anchor_y="center", align_x=BAR_MARGIN)
        self.strip.add(right, anchor_x="right", anchor_y="center", align_x=-BAR_MARGIN)

        self.root = UIAnchorLayout()
        self.root.add(self.strip, anchor_x="center", anchor_y="bottom")
        self.root.add(
            self.build_panel.panel,
            anchor_x="left",
            anchor_y="bottom",
            align_x=BAR_MARGIN,
            align_y=BAR_HEIGHT + PANEL_GAP,
        )
        self.root.add(
            self.energy_panel.panel,
            anchor_x="left",
            anchor_y="bottom",
            align_x=BAR_MARGIN,
            align_y=BAR_HEIGHT + PANEL_GAP,
        )
        self.root.add(
            self.view_panel,
            anchor_x="right",
            anchor_y="bottom",
            align_x=-BAR_MARGIN,
            align_y=BAR_HEIGHT + PANEL_GAP,
        )

    def _toggle(self, section):
        for name, panel in self._panels.items():
            panel.visible = (name == section) and not panel.visible
            self._section_buttons[name].selected = panel.visible

    def update(self):
        self.energy_panel.update()

    def _toggle_grid(self):
        self.grid_button.text = grid_text(self._on_toggle_grid())

    def _toggle_heat(self):
        self.heat_button.text = heat_text(self._on_toggle_heat())

    def set_selected(self, kind):
        self.build_panel.set_selected(kind)

    def set_enabled(self, enabled):
        buttons = (
            *self._section_buttons.values(),
            self.menu_button,
            self.grid_button,
            self.heat_button,
        )
        for button in buttons:
            button.disabled = not enabled
        self.build_panel.set_enabled(enabled)
