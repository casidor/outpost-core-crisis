"""Help window: section buttons on the left, the chosen section's text on the right."""

from collections.abc import Callable
from functools import partial

from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.ui.menus.help_text import HelpSection, HotkeySource, help_sections
from src.ui.rich_text import RichText
from src.ui.theme import FONT_SIZE_BIG, px
from src.ui.widgets import Button, Panel, Title

SECTION_WIDTH = 220
SECTION_HEIGHT = 36
TEXT_WIDTH = 560
TEXT_HEIGHT = 420
BACK_WIDTH = 260
BACK_HEIGHT = 44


class HelpMenu:
    """Centred help panel; hotkeys gives the current bindings for the controls page."""

    def __init__(self, hotkeys: HotkeySource, on_back: Callable[[], None]) -> None:
        self.sections = help_sections(hotkeys)
        self._current = self.sections[0]
        self.buttons = [
            Button(section.title, partial(self.show, section), SECTION_WIDTH, SECTION_HEIGHT)
            for section in self.sections
        ]
        self.text = RichText(TEXT_WIDTH, TEXT_HEIGHT)

        content = UIBoxLayout(
            vertical=False,
            space_between=px(14),
            align="top",
            children=[
                UIBoxLayout(vertical=True, space_between=px(4), children=self.buttons),
                self.text,
            ],
        )
        self.panel = Panel(
            [
                Title("Довідка", size=FONT_SIZE_BIG),
                content,
                Button("Назад", on_back, BACK_WIDTH, BACK_HEIGHT),
            ],
            space=14,
            padding=30,
        )
        self.panel.visible = False

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="center", anchor_y="center")
        self.show(self._current)

    @property
    def visible(self) -> bool:
        return bool(self.panel.visible)

    @visible.setter
    def visible(self, value: bool) -> None:
        if value:
            self.show(self._current)
        self.panel.visible = value

    def show(self, section: HelpSection) -> None:
        """Show a section's text from the top and mark its button."""
        self._current = section
        self.text.show(section.text())
        for button, item in zip(self.buttons, self.sections):
            button.selected = item is section
