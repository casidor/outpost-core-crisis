import math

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


def direction_for(key):
    return KEY_DIRECTIONS.get(key)


def pan_vector(held):
    dx = sum(KEY_DIRECTIONS[key][0] for key in held)
    dy = sum(KEY_DIRECTIONS[key][1] for key in held)
    length = math.hypot(dx, dy)
    if length == 0:
        return 0.0, 0.0
    return dx / length, dy / length