from arcade.gui import UIAnchorLayout, UIBoxLayout, UIFlatButton, UILabel

from src.ui.build_panel import BuildPanel
from src.ui.theme import (
    BAR_COLOR,
    BAR_HEIGHT,
    BORDER_COLOR,
    FONT_NAME,
    FONT_SIZE,
    PANEL_COLOR,
    TEXT_COLOR,
    button_style,
)

BAR_BUTTON_WIDTH = 160
BAR_BUTTON_HEIGHT = 26
BAR_MARGIN = 4
PANEL_GAP = 4
VIEW_BUTTON_WIDTH = 200


def grid_text(show_grid):
    return f"Сітка: {'так' if show_grid else 'ні'}"


class BottomBar:
    def __init__(self, on_select, on_toggle_grid, on_menu, show_grid):
        self._on_toggle_grid = on_toggle_grid
        self.build_panel = BuildPanel(on_select)

        self.grid_button = self._button(
            grid_text(show_grid), self._toggle_grid, VIEW_BUTTON_WIDTH, 32
        )
        self.view_panel = UIBoxLayout(vertical=True, space_between=8)
        self.view_panel.add(
            UILabel(text="Вигляд", font_name=FONT_NAME, font_size=FONT_SIZE, text_color=TEXT_COLOR)
        )
        self.view_panel.add(self.grid_button)
        self.view_panel.with_padding(all=8)
        self.view_panel.with_background(color=PANEL_COLOR)
        self.view_panel.with_border(color=BORDER_COLOR, width=2)
        self.view_panel.visible = False

        self._titles = {"build": "Будівництво", "view": "Вигляд"}
        self._panels = {"build": self.build_panel, "view": self.view_panel}
        self._section_buttons = {
            "build": self._button("Будівництво", lambda: self._toggle("build")),
            "view": self._button("Вигляд", lambda: self._toggle("view")),
        }
        self.menu_button = self._button("Меню", on_menu)

        left = UIBoxLayout(vertical=False, space_between=4)
        left.add(self._section_buttons["build"])
        right = UIBoxLayout(vertical=False, space_between=4)
        right.add(self._section_buttons["view"])
        right.add(self.menu_button)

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

    @staticmethod
    def _button(text, handler, width=BAR_BUTTON_WIDTH, height=BAR_BUTTON_HEIGHT):
        button = UIFlatButton(
            text=text, width=width, height=height, style=button_style()
        )
        button.event("on_click")(lambda event: handler())
        return button

    def _toggle(self, section):
        for name, panel in self._panels.items():
            panel.visible = (name == section) and not panel.visible
        for name, button in self._section_buttons.items():
            prefix = "> " if self._panels[name].visible else ""
            button.text = prefix + self._titles[name]

    def _toggle_grid(self):
        self.grid_button.text = grid_text(self._on_toggle_grid())

    def set_selected(self, kind):
        self.build_panel.set_selected(kind)

    def set_enabled(self, enabled):
        for button in (*self._section_buttons.values(), self.menu_button, self.grid_button):
            button.disabled = not enabled
        self.build_panel.set_enabled(enabled)