from dataclasses import replace

import arcade
from arcade.gui import UISlider, UITextureButton
from arcade.gui.style import UIStyleBase
from arcade.types import Color

FONT_NAME = ("Tahoma", "Arial",)

FONT_SIZE = 12
FONT_SIZE_BIG = 36

TEXT_COLOR = Color(226, 228, 232, 255)
DIM_TEXT_COLOR = Color(150, 156, 168, 255)
DISABLED_TEXT_COLOR = Color(100, 104, 114, 255)
BAR_COLOR = Color(40, 43, 52, 255)
OUTLINE_COLOR = Color(24, 22, 28, 255)
DIVIDER_COLOR = Color(58, 62, 74, 255)

GOLD = Color(230, 190, 80, 255)
VIOLET = Color(170, 90, 230, 255)
ORANGE = Color(240, 150, 50, 255)
BLUE = Color(90, 190, 245, 255)
GREEN = Color(90, 210, 120, 255)
RED = Color(235, 90, 80, 255)
ACCENT_COLOR = ORANGE

ACCENTS = {"gold": GOLD, "violet": VIOLET, "orange": ORANGE, "blue": BLUE, "green": GREEN}

BAR_HEIGHT = 35
ICON_SIZE = 48


def load_fonts():
    arcade.resources.load_liberation_fonts()


def button_style(size=FONT_SIZE) -> dict[str, UIStyleBase]:
    normal = UITextureButton.UIStyle(font_name=FONT_NAME, font_size=size, font_color=TEXT_COLOR)
    return {
        "normal": normal,
        "hover": normal,
        "press": replace(normal, font_color=DIM_TEXT_COLOR),
        "disabled": replace(normal, font_color=DISABLED_TEXT_COLOR),
    }


def slider_style():
    return {
        state: replace(style, filled_track=ACCENT_COLOR, border=OUTLINE_COLOR)
        for state, style in UISlider.DEFAULT_STYLE.items()
    }
