"""Key-to-direction mapping for camera movement."""

import math
from collections.abc import Iterable

import arcade

KEY_DIRECTIONS = {
    arcade.key.W: (0, 1),
    arcade.key.UP: (0, 1),
    arcade.key.S: (0, -1),
    arcade.key.DOWN: (0, -1),
    arcade.key.A: (-1, 0),
    arcade.key.LEFT: (-1, 0),
    arcade.key.D: (1, 0),
    arcade.key.RIGHT: (1, 0),
}


def pan_vector(held: Iterable[int]) -> tuple[float, float]:
    """Unit direction from held movement keys; opposite keys cancel out."""
    directions = [KEY_DIRECTIONS[key] for key in held if key in KEY_DIRECTIONS]
    dx = sum(x for x, _ in directions)
    dy = sum(y for _, y in directions)
    length = math.hypot(dx, dy)
    if length == 0:
        return 0.0, 0.0
    return dx / length, dy / length