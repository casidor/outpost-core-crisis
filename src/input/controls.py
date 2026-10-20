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
MOVE_INTERVAL = 0.08

def direction_for(key):
    return KEY_DIRECTIONS.get(key)


def handle_key(key, cursor):
    direction = direction_for(key)
    if direction is not None:
        cursor.move(*direction)


def handle_held(held, cursor):
    for key in held:
        handle_key(key, cursor)