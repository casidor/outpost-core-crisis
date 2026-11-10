from dataclasses import replace

import arcade
from arcade.gui import UIFlatButton
from arcade.types import Color

FONT_NAME = ("Tahoma", "Arial",)

FONT_SIZE = 12
FONT_SIZE_BIG = 36

PANEL_COLOR = Color(0, 0, 0, 170)
BAR_COLOR = Color(20, 24, 28, 255)
BORDER_COLOR = arcade.color.DIM_GRAY
TEXT_COLOR = arcade.color.WHITE

BAR_HEIGHT = 35
ICON_SIZE = 48


def load_fonts():
    arcade.resources.load_liberation_fonts()


def button_style():
    return {
        state: replace(style, font_name=FONT_NAME, font_size=FONT_SIZE)
        for state, style in UIFlatButton.DEFAULT_STYLE.items()
    }


def tinted_style(color):
    return {
        state: replace(style, font_name=FONT_NAME, font_size=FONT_SIZE_BIG // 2, bg=color)
        for state, style in UIFlatButton.DEFAULT_STYLE.items()
    }