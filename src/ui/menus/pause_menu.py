"""Pause menu: resume, save, load, settings, help, exit to the main menu."""

from collections.abc import Callable

from arcade.gui import UIAnchorLayout

from src.ui.theme import DIM_TEXT_COLOR, FONT_SIZE_BIG
from src.ui.widgets import Button, Label, Panel, Title

BUTTON_WIDTH = 260
BUTTON_HEIGHT = 44


Action = Callable[[], None]


class PauseMenu:
    """Centred panel with the pause actions; info is a dim line under the title."""

    def __init__(
        self,
        on_resume: Action,
        on_save: Action,
        on_load: Action,
        on_settings: Action,
        on_help: Action,
        on_menu: Action,
        info: str = "",
    ) -> None:
        buttons = [
            Button(text, handler, BUTTON_WIDTH, BUTTON_HEIGHT)
            for text, handler in (
                ("Продовжити", on_resume),
                ("Зберегти", on_save),
                ("Завантажити", on_load),
                ("Налаштування", on_settings),
                ("Довідка", on_help),
                ("В меню", on_menu),
            )
        ]
        self.panel = Panel(
            [Title("Пауза", size=FONT_SIZE_BIG), Label(info, color=DIM_TEXT_COLOR), *buttons],
            space=14,
            padding=30,
        )
        self.panel.visible = False

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="center", anchor_y="center")

    @property
    def visible(self) -> bool:
        return bool(self.panel.visible)

    @visible.setter
    def visible(self, value: bool) -> None:
        self.panel.visible = value
