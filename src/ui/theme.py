from dataclasses import replace

import arcade
from arcade.gui import UIFlatButton
from arcade.types import Color

FONT_NAME = ("Tahoma", "Arial",)

FONT_SIZE = 12
FONT_SIZE_BIG = 36

PANEL_COLOR = Color(0, 0, 0, 170)
BORDER_COLOR = arcade.color.DIM_GRAY
TEXT_COLOR = arcade.color.WHITE


def load_fonts():
    arcade.resources.load_liberation_fonts()

def button_style():
    return {
        state: replace(style, font_name=FONT_NAME, font_size=FONT_SIZE)
        for state, style in UIFlatButton.DEFAULT_STYLE.items()
    }