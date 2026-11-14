from functools import partial

from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.ui.build_panel import BuildPanel
from src.ui.theme import BAR_COLOR, BAR_HEIGHT, BORDER_COLOR
from src.ui.widgets import Button, Label, Panel

BAR_BUTTON_WIDTH = 160
BAR_BUTTON_HEIGHT = 26
BAR_MARGIN = 4
BAR_SPACE = 4
PANEL_GAP = 4
VIEW_BUTTON_WIDTH = 200
VIEW_BUTTON_HEIGHT = 32


def grid_text(show_grid):
    return f"Сітка: {'так' if show_grid else 'ні'}"


def bar_button(text, handler):
    return Button(text, handler, BAR_BUTTON_WIDTH, BAR_BUTTON_HEIGHT)


class BottomBar:
    def __init__(self, on_select, on_toggle_grid, on_menu, show_grid):
        self._on_toggle_grid = on_toggle_grid
        self.build_panel = BuildPanel(on_select)

        self.grid_button = Button(
            grid_text(show_grid), self._toggle_grid, VIEW_BUTTON_WIDTH, VIEW_BUTTON_HEIGHT
        )
        self.view_panel = Panel([Label("Вигляд"), self.grid_button], space=8)
        self.view_panel.visible = False

        self._panels = {"build": self.build_panel.panel, "view": self.view_panel}
        self._section_buttons = {
            "build": bar_button("Будівництво", partial(self._toggle, "build")),
            "view": bar_button("Вигляд", partial(self._toggle, "view")),
        }
        self.menu_button = bar_button("Меню", on_menu)

        left = UIBoxLayout(
            vertical=False, space_between=BAR_SPACE, children=[self._section_buttons["build"]]
        )
        right = UIBoxLayout(
            vertical=False,
            space_between=BAR_SPACE,
            children=[self._section_buttons["view"], self.menu_button],
        )

        self.strip = UIAnchorLayout(size_hint=(1, None), height=BAR_HEIGHT)
        self.strip.with_background(color=BAR_COLOR)
        self.strip.with_border(color=BORDER_COLOR, width=2)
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
            self.view_panel,
            anchor_x="right",
            anchor_y="bottom",
            align_x=-BAR_MARGIN,
            align_y=BAR_HEIGHT + PANEL_GAP,
        )
        self.panels = [self.strip, self.build_panel.panel, self.view_panel]

    def _toggle(self, section):
        for name, panel in self._panels.items():
            panel.visible = (name == section) and not panel.visible
            self._section_buttons[name].selected = panel.visible

    def _toggle_grid(self):
        self.grid_button.text = grid_text(self._on_toggle_grid())

    def set_selected(self, kind):
        self.build_panel.set_selected(kind)

    def set_enabled(self, enabled):
        for button in (*self._section_buttons.values(), self.menu_button, self.grid_button):
            button.disabled = not enabled
        self.build_panel.set_enabled(enabled)
