from dataclasses import replace

import arcade
from arcade.gui import UIFlatButton, UISlider
from arcade.types import Color

FONT_NAME = ("Tahoma", "Arial",)

FONT_SIZE = 12
FONT_SIZE_BIG = 36

PANEL_COLOR = Color(0, 0, 0, 170)
BAR_COLOR = Color(20, 24, 28, 255)
BORDER_COLOR = arcade.color.DIM_GRAY
TEXT_COLOR = arcade.color.WHITE
ACCENT_COLOR = Color(255, 190, 60, 255)

BAR_HEIGHT = 35
ICON_SIZE = 48
SELECTED_BORDER_WIDTH = 2


def load_fonts():
    arcade.resources.load_liberation_fonts()


def button_style():
    return {
        state: replace(style, font_name=FONT_NAME, font_size=FONT_SIZE)
        for state, style in UIFlatButton.DEFAULT_STYLE.items()
    }


def slider_style():
    return {
        state: replace(style, filled_track=ACCENT_COLOR, border=BORDER_COLOR)
        for state, style in UISlider.DEFAULT_STYLE.items()
    }


def tinted_style(color):
    return {
        state: replace(style, font_name=FONT_NAME, font_size=FONT_SIZE_BIG // 2, bg=color)
        for state, style in UIFlatButton.DEFAULT_STYLE.items()
    }


def selected_style(style):
    return {
        state: state_style
        if state == "disabled"
        else replace(state_style, border=ACCENT_COLOR, border_width=SELECTED_BORDER_WIDTH)
        for state, state_style in style.items()
    }
