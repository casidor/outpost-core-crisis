from dataclasses import replace
from pathlib import Path

import arcade
from arcade.gui.style import UIStyleBase
from arcade.gui.widgets.buttons import UITextureButtonStyle
from arcade.types import Color

FONT_NAME = ("Tahoma", "Arial",)
TITLE_FONT = ("Pixeloid Sans",)
TITLE_PIXEL_PT = 6.75  # Pixeloid is drawn on a 9px grid: 9px = 6.75pt at 96 dpi
FONT_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"

FONT_SIZE = 12
FONT_SIZE_BIG = 36

TEXT_COLOR = Color(226, 228, 232, 255)
DIM_TEXT_COLOR = Color(150, 156, 168, 255)
DISABLED_TEXT_COLOR = Color(100, 104, 114, 255)
BAR_COLOR = Color(40, 43, 52, 255)
OUTLINE_COLOR = Color(24, 22, 28, 255)
DIVIDER_COLOR = Color(58, 62, 74, 255)
WELL_COLOR = Color(18, 18, 24, 255)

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

UI_SCALES = (1.0, 1.25, 1.5, 1.75, 2.0)
_ui_scale = 1.0


def set_ui_scale(scale: float) -> None:
    global _ui_scale
    _ui_scale = max(1.0, float(scale))


def ui_scale() -> float:
    return _ui_scale


def px(value: float) -> int:
    """Розмір інтерфейсу (відступи, ширини кнопок) — дробовий множник, ціле число пікселів."""
    return round(value * _ui_scale)


def tex_scale() -> int:
    """Піксель-арт текстури масштабуються лише в ціле число разів."""
    return int(_ui_scale)


def tx(value: int) -> int:
    return value * tex_scale()


def font_size(size: float) -> float:
    return size * _ui_scale


def title_font_size(size: float) -> float:
    """Піксельний шрифт чіткий лише в розмірах, кратних його сітці, мінімум 2 пікселі сітки."""
    return max(2, round(size * _ui_scale / TITLE_PIXEL_PT)) * TITLE_PIXEL_PT


def load_fonts() -> None:
    """Register the bundled pixel fonts and arcade's fallback fonts."""
    arcade.resources.load_liberation_fonts()
    for path in sorted(FONT_DIR.glob("*.ttf")):
        arcade.load_font(path)


def button_style(
    size: float = FONT_SIZE, title: bool = False
) -> dict[str, UIStyleBase]:
    """Text styles of a button for each state: normal, hover, press and disabled."""
    # arcade types font_size as int, but takes floats; title sizes must stay on the
    # 6.75 pt pixel grid, so they are not rounded.
    normal = UITextureButtonStyle(
        font_name=TITLE_FONT if title else FONT_NAME,
        font_size=title_font_size(size) if title else font_size(size),  # type: ignore[arg-type]
        font_color=TEXT_COLOR,
    )
    return {
        "normal": normal,
        "hover": normal,
        "press": replace(normal, font_color=DIM_TEXT_COLOR),
        "disabled": replace(normal, font_color=DISABLED_TEXT_COLOR),
    }
