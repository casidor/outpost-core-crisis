import arcade

from src.world.grid import TILE_TYPES

TILE_SIZE = 32
TILE_COLORS = {
    TILE_TYPES["ground"]: arcade.color.DARK_GREEN,
    TILE_TYPES["rock"]: arcade.color.GRAY,
}
UNKNOWN_COLOR = arcade.color.BLACK
GRID_COLOR = arcade.color.DIM_GRAY
CURSOR_COLOR = arcade.color.YELLOW

def tile_color(tile):
    return TILE_COLORS.get(tile, UNKNOWN_COLOR)


class FieldRenderer:
    def __init__(self, field):
        self._cols = len(field[0])
        self._rows = len(field)
        self._sprites = arcade.SpriteList()
        for y, row in enumerate(field):
            for x, tile in enumerate(row):
                self._sprites.append(
                    arcade.SpriteSolidColor(
                        TILE_SIZE,
                        TILE_SIZE,
                        center_x=x * TILE_SIZE + TILE_SIZE / 2,
                        center_y=y * TILE_SIZE + TILE_SIZE / 2,
                        color=tile_color(tile),
                    )
                )

    @property
    def width_px(self):
        return self._cols * TILE_SIZE

    @property
    def height_px(self):
        return self._rows * TILE_SIZE

    def update_tile(self, x, y, tile):
        self._sprites[y * self._cols + x].color = tile_color(tile)

    def cell_at(self, screen_x, screen_y):
        x = int(screen_x // TILE_SIZE)
        y = int(screen_y // TILE_SIZE)
        if 0 <= x < self._cols and 0 <= y < self._rows:
            return x, y
        return None

    def draw(self):
        self._sprites.draw()

    def draw_grid(self):
        for col in range(self._cols + 1):
            x = col * TILE_SIZE
            arcade.draw_line(x, 0, x, self.height_px, GRID_COLOR)
        for row in range(self._rows + 1):
            y = row * TILE_SIZE
            arcade.draw_line(0, y, self.width_px, y, GRID_COLOR)
    def draw_cursor(self, x, y):
        arcade.draw_lbwh_rectangle_outline(
            x * TILE_SIZE,
            y * TILE_SIZE,
            TILE_SIZE,
            TILE_SIZE,
            CURSOR_COLOR,
            3,
        )