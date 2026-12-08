"""UI textures cut from assets/ui/ui.png: panels, buttons, wells and tinted icons."""

from functools import cache
from pathlib import Path

import arcade
from arcade.gui import NinePatchTexture
from PIL import Image, ImageChops

from src.ui.theme import tex_scale

UI_SHEET = Path(__file__).resolve().parents[3] / "assets" / "ui" / "ui.png"

PANEL_BORDER = 10
BUTTON_BORDER = 6
WELL_BORDER = 4

RECTS = {
    "panel_gold": (0, 0, 48, 48),
    "panel_violet": (48, 0, 48, 48),
    "panel_orange": (96, 0, 48, 48),
    "panel_blue": (144, 0, 48, 48),
    "panel_green": (192, 0, 48, 48),
    "panel_none": (240, 0, 48, 48),
    "button_normal": (288, 0, 32, 32),
    "button_hover": (336, 0, 32, 32),
    "button_press": (0, 48, 32, 32),
    "button_disabled": (48, 48, 32, 32),
    "button_selected_gold": (96, 48, 32, 32),
    "button_selected_violet": (144, 48, 32, 32),
    "button_selected_orange": (192, 48, 32, 32),
    "button_selected_blue": (240, 48, 32, 32),
    "button_selected_green": (288, 48, 32, 32),
    "well": (336, 48, 16, 16),
    "knob": (0, 96, 10, 24),
    "icon_pause": (0, 144, 18, 18),
    "icon_speed1": (18, 144, 18, 18),
    "icon_speed2": (36, 144, 18, 18),
    "icon_speed3": (54, 144, 18, 18),
    "icon_hammer": (72, 144, 18, 18),
    "icon_bolt": (90, 144, 18, 18),
    "icon_gear": (108, 144, 18, 18),
    "icon_menu": (126, 144, 18, 18),
    "icon_close": (144, 144, 18, 18),
    "icon_collapse": (162, 144, 18, 18),
    "icon_terrain": (180, 144, 18, 18),
    "icon_deposit": (198, 144, 18, 18),
    "icon_building": (216, 144, 18, 18),
    "icon_network": (234, 144, 18, 18),
    "icon_corrosion": (252, 144, 18, 18),
    "icon_heat": (270, 144, 18, 18),
    "icon_save": (288, 144, 18, 18),
}


@cache
def _sheet() -> Image.Image:
    return Image.open(UI_SHEET).convert("RGBA")


def _crop(name: str, scale: int) -> Image.Image:
    x, y, w, h = RECTS[name]
    image = _sheet().crop((x, y, x + w, y + h))
    if scale == 1:
        return image
    return image.resize((w * scale, h * scale), Image.Resampling.NEAREST)


@cache
def _texture(name: str, scale: int) -> arcade.Texture:
    return arcade.Texture(_crop(name, scale), hash=f"ui:{name}:{scale}")


def texture(name: str) -> arcade.Texture:
    return _texture(name, tex_scale())


@cache
def _nine_patch(name: str, border: int, scale: int) -> NinePatchTexture:
    border *= scale
    return NinePatchTexture(border, border, border, border, _texture(name, scale))


def panel(accent: str | None) -> NinePatchTexture:
    """Stretchable panel frame; accent is a colour name or None for a plain frame."""
    return _nine_patch(f"panel_{accent or 'none'}", PANEL_BORDER, tex_scale())


def button(state: str) -> NinePatchTexture:
    return _nine_patch(f"button_{state}", BUTTON_BORDER, tex_scale())


def well() -> NinePatchTexture:
    return _nine_patch("well", WELL_BORDER, tex_scale())


def icon(
    name: str, color: tuple[int, int, int] | tuple[int, int, int, int]
) -> arcade.Texture:
    """White icon tinted to color; alpha of color is ignored."""
    return _icon(name, tuple(color[:3]), tex_scale())


@cache
def _icon(name: str, color: tuple[int, int, int], scale: int) -> arcade.Texture:
    image = _crop(f"icon_{name}", scale)
    r, g, b = color[:3]
    tinted = ImageChops.multiply(image, Image.new("RGBA", image.size, (r, g, b, 255)))
    return arcade.Texture(tinted, hash=f"ui:icon:{name}:{r},{g},{b}:{scale}")
