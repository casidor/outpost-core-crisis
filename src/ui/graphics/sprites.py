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


def _sheet(name):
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


def item(kind):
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


def ground(variant):
    return _sheet("terrain")[layout.ground_index(variant)]


def rock(mask, variant):
    return _sheet("rocks")[layout.rock_index(mask, variant)]


def corrosion(mask, stage, variant):
    return _sheet("corrosion")[layout.corrosion_index(mask, stage, variant)]


def deposit(kind, variant, depleted):
    return _sheet("deposits")[layout.deposit_index(kind, variant, depleted)]


def building(kind, frame):
    return _sheet("buildings")[layout.building_index(kind, frame)]


def drill_head(frame):
    return _sheet("buildings")[layout.drill_head_index(frame)]


def ruin(kind):
    return _sheet("ruins")[layout.ruin_index(kind)]


def corrosion_core(frame):
    return _sheet("cores")[layout.core_index(frame)]


def tentacle_head(frame):
    return _sheet("cores")[layout.tentacle_head_index(frame)]


def blob_mask(occupied, x, y):
    mask = 0
    for bit, dx, dy in _CARDINALS:
        if occupied(x + dx, y + dy):
            mask |= bit
    for bit, required, dx, dy in _DIAGONALS:
        if mask & required == required and occupied(x + dx, y + dy):
            mask |= bit
    return mask


def variant(x, y, count):
    h = (x * 73856093) ^ (y * 19349663)
    h = (h ^ (h >> 13)) * 1274126177
    return (h ^ (h >> 16)) % count


_icons: dict[tuple[str, int], arcade.Texture] = {}


def building_icon(kind, scale=2):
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
