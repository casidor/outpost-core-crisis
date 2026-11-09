from arcade.gui import UIAnchorLayout, UIBoxLayout, UIFlatButton, UILabel

from src.ui.theme import (
    BORDER_COLOR,
    FONT_NAME,
    FONT_SIZE_BIG,
    PANEL_COLOR,
    TEXT_COLOR,
    button_style,
)

BUTTON_WIDTH = 260
BUTTON_HEIGHT = 44


class PauseMenu:
    def __init__(self, on_resume, on_save, on_menu):
        self.panel = UIBoxLayout(vertical=True, space_between=14)
        self.panel.add(
            UILabel(text="Пауза", font_name=FONT_NAME, font_size=FONT_SIZE_BIG, text_color=TEXT_COLOR)
        )
        for text, handler in (
            ("Продовжити", on_resume),
            ("Зберегти", on_save),
            ("В меню", on_menu),
        ):
            self.panel.add(self._button(text, handler))
        self.panel.with_padding(all=30)
        self.panel.with_background(color=PANEL_COLOR)
        self.panel.with_border(color=BORDER_COLOR, width=2)
        self.panel.visible = False

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="center", anchor_y="center")

    @staticmethod
    def _button(text, handler):
        button = UIFlatButton(
            text=text, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, style=button_style()
        )
        button.event("on_click")(lambda event: handler())
        return button

    @property
    def visible(self):
        return self.panel.visible

    @visible.setter
    def visible(self, value):
        self.panel.visible = value