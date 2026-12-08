"""Small map picture for the new game menu: rock, deposits and the starting base."""

import arcade
from PIL import Image

from src.world.terrain import TILE_TYPES
from src.world.world import World

GROUND = (104, 88, 68)
ROCK = (148, 148, 156)
BASE = (90, 170, 255)
DEPOSIT_COLORS = {
    "iron": (200, 110, 70),
    "coal": (40, 40, 48),
    "copper": (230, 150, 60),
    "crystal": (90, 220, 230),
}
CELL = 3
BASE_RADIUS = 1


def preview_image(world: World) -> Image.Image:
    """One pixel per cell, scaled up CELL times; the y axis is flipped for images."""
    image = Image.new("RGBA", (world.cols, world.rows), GROUND)
    pixels = image.load()
    assert pixels is not None
    top = world.rows - 1
    for y in range(world.rows):
        for x in range(world.cols):
            if world.terrain.get(x, y) == TILE_TYPES["rock"]:
                pixels[x, top - y] = ROCK
    for x, y, deposit in world.deposits.occupied():
        pixels[x, top - y] = DEPOSIT_COLORS.get(deposit.kind, ROCK)
    for x, y, _ in world.buildings.occupied():
        for cy in range(y - BASE_RADIUS, y + BASE_RADIUS + 1):
            for cx in range(x - BASE_RADIUS, x + BASE_RADIUS + 1):
                if world.in_bounds(cx, cy):
                    pixels[cx, top - cy] = BASE
    size = (world.cols * CELL, world.rows * CELL)
    return image.resize(size, Image.Resampling.NEAREST)


def preview_texture(world: World, key: str) -> arcade.Texture:
    return arcade.Texture(
        preview_image(world),
        hash=f"map_preview:{key}",
        hit_box_algorithm=arcade.hitbox.algo_bounding_box,
    )
