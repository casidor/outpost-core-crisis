"""Game sprites cut from the sheets in assets/sprites, loaded once and cached."""

from collections.abc import Callable
from pathlib import Path

import arcade
from PIL import Image

from src.ui.graphics import sprite_layout as layout

ASSET_DIR = Path(__file__).resolve().parents[3] / "assets" / "sprites"

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
NORTH_EAST, SOUTH_EAST, SOUTH_WEST, NORTH_WEST = 16, 32, 64, 128

_CARDINALS = ((NORTH, 0, 1), (EAST, 1, 0), (SOUTH, 0, -1), (WEST, -1, 0))
_DIAGONALS = (
    (NORTH_EAST, NORTH | EAST, 1, 1),
    (SOUTH_EAST, SOUTH | EAST, 1, -1),
    (SOUTH_WEST, SOUTH | WEST, -1, -1),
    (NORTH_WEST, NORTH | WEST, -1, 1),
)
NEIGHBOR_OFFSETS = tuple(
    (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy
)

_sheets: dict[str, list[arcade.Texture]] = {}


def _sheet(name: str) -> list[arcade.Texture]:
    """All tiles of a TILE_SIZE sheet; the sheet is cut on first use."""
    textures = _sheets.get(name)
    if textures is None:
        columns, count = layout.SHEETS[name]
        textures = arcade.SpriteSheet(ASSET_DIR / f"{name}.png").get_texture_grid(
            size=(layout.TILE_SIZE, layout.TILE_SIZE),
            columns=columns,
            count=count,
            hit_box_algorithm=arcade.hitbox.algo_bounding_box,
        )
        _sheets[name] = textures
    return textures


def item(kind: str) -> arcade.Texture:
    """Small resource icon; items use their own ITEM_SIZE grid."""
    textures = _sheets.get("items")
    if textures is None:
        textures = arcade.SpriteSheet(ASSET_DIR / "items.png").get_texture_grid(
            size=(layout.ITEM_SIZE, layout.ITEM_SIZE),
            columns=len(layout.ITEM_COLUMNS),
            count=len(layout.ITEM_COLUMNS),
            hit_box_algorithm=arcade.hitbox.algo_bounding_box,
        )
        _sheets["items"] = textures
    return textures[layout.item_index(kind)]


def ground(variant: int) -> arcade.Texture:
    return _sheet("terrain")[layout.ground_index(variant)]


def rock(mask: int, variant: int) -> arcade.Texture:
    return _sheet("rocks")[layout.rock_index(mask, variant)]


def corrosion(mask: int, stage: int, variant: int) -> arcade.Texture:
    return _sheet("corrosion")[layout.corrosion_index(mask, stage, variant)]


def deposit(kind: str, variant: int, depleted: bool) -> arcade.Texture:
    return _sheet("deposits")[layout.deposit_index(kind, variant, depleted)]


def building(kind: str, frame: int) -> arcade.Texture:
    return _sheet("buildings")[layout.building_index(kind, frame)]


def drill_head(frame: int) -> arcade.Texture:
    return _sheet("buildings")[layout.drill_head_index(frame)]


def ruin(kind: str) -> arcade.Texture:
    return _sheet("ruins")[layout.ruin_index(kind)]


def corrosion_core(frame: int) -> arcade.Texture:
    return _sheet("cores")[layout.core_index(frame)]


def tentacle_head(frame: int) -> arcade.Texture:
    return _sheet("cores")[layout.tentacle_head_index(frame)]


def blob_mask(occupied: Callable[[int, int], bool], x: int, y: int) -> int:
    """Bit mask of occupied neighbours for picking a connected (blob) tile.

    A diagonal bit is set only when both adjacent sides are set too, which keeps
    the number of distinct tiles small.
    """
    mask = 0
    for bit, dx, dy in _CARDINALS:
        if occupied(x + dx, y + dy):
            mask |= bit
    for bit, required, dx, dy in _DIAGONALS:
        if mask & required == required and occupied(x + dx, y + dy):
            mask |= bit
    return mask


def variant(x: int, y: int, count: int) -> int:
    """Stable pseudo-random variant 0..count-1 for a cell, the same every frame."""
    h = (x * 73856093) ^ (y * 19349663)
    h = (h ^ (h >> 13)) * 1274126177
    return (h ^ (h >> 16)) % count


_icons: dict[tuple[str, int], arcade.Texture] = {}


def building_icon(kind: str, scale: int = 2) -> arcade.Texture:
    """First frame of a building enlarged scale times; a drill gets its head on top."""
    key = (kind, scale)
    texture = _icons.get(key)
    if texture is None:
        image = building(kind, 0).image.copy()
        if kind == "drill":
            image.alpha_composite(drill_head(0).image)
        size = layout.TILE_SIZE * scale
        image = image.resize((size, size), Image.Resampling.NEAREST)
        texture = arcade.Texture(image, hash=f"building_icon:{kind}:{scale}")
        _icons[key] = texture
    return texture
