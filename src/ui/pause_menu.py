from arcade.gui import UIAnchorLayout

from src.ui.theme import FONT_SIZE_BIG
from src.ui.widgets import Button, Panel, Title

BUTTON_WIDTH = 260
BUTTON_HEIGHT = 44


class PauseMenu:
    def __init__(self, on_resume, on_save, on_load, on_settings, on_menu):
        buttons = [
            Button(text, handler, BUTTON_WIDTH, BUTTON_HEIGHT)
            for text, handler in (
                ("Продовжити", on_resume),
                ("Зберегти", on_save),
                ("Завантажити", on_load),
                ("Налаштування", on_settings),
                ("В меню", on_menu),
            )
        ]
        self.panel = Panel(
            [Title("Пауза", size=FONT_SIZE_BIG), *buttons], space=14, padding=30
        )
        self.panel.visible = False

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="center", anchor_y="center")

    @property
    def visible(self):
        return self.panel.visible

    @visible.setter
    def visible(self, value):
        self.panel.visible = value
