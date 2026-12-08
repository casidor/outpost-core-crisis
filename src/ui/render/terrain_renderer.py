import arcade

from src.ui.graphics import sprites
from src.ui.graphics.sprite_layout import GROUND_VARIANTS, ROCK_VARIANTS
from src.ui.render.layer_renderer import TILE_SIZE, LayerRenderer
from src.world.terrain import TILE_TYPES

TILE_COLORS = {
    TILE_TYPES["ground"]: arcade.color.DARK_GREEN,
    TILE_TYPES["rock"]: arcade.color.GRAY,
}
UNKNOWN_COLOR = arcade.color.BLACK
GRID_COLOR = (*arcade.color.DIM_GRAY[:3], 70)
ROCK = TILE_TYPES["rock"]


def tile_color(tile):
    return TILE_COLORS.get(tile, UNKNOWN_COLOR)


class TerrainRenderer(LayerRenderer):
    def __init__(self, world):
        super().__init__(world)
        self._sprites = arcade.SpriteList()
        for y in range(world.rows):
            for x in range(world.cols):
                center_x, center_y = self.cell_center(x, y)
                self._sprites.append(
                    arcade.Sprite(
                        self._texture(x, y), center_x=center_x, center_y=center_y
                    )
                )
        self._grid_points = self._build_grid_points()
        world.terrain.subscribe(self._on_tile_changed)

    def _is_rock(self, x, y):
        terrain = self.world.terrain
        return not terrain.in_bounds(x, y) or terrain.get(x, y) == ROCK

    def _texture(self, x, y):
        if self._is_rock(x, y):
            mask = sprites.blob_mask(self._is_rock, x, y)
            return sprites.rock(mask, sprites.variant(x, y, ROCK_VARIANTS))
        return sprites.ground(sprites.variant(x, y, GROUND_VARIANTS))

    def _on_tile_changed(self, x, y, _tile):
        for dx, dy in ((0, 0), *sprites.NEIGHBOR_OFFSETS):
            cx, cy = x + dx, y + dy
            if self.world.terrain.in_bounds(cx, cy):
                self._sprites[cy * self.world.cols + cx].texture = self._texture(cx, cy)

    def _build_grid_points(self):
        width = self.world.cols * TILE_SIZE
        height = self.world.rows * TILE_SIZE
        points = []
        for col in range(self.world.cols + 1):
            points += [(col * TILE_SIZE, 0), (col * TILE_SIZE, height)]
        for row in range(self.world.rows + 1):
            points += [(0, row * TILE_SIZE), (width, row * TILE_SIZE)]
        return points

    def draw(self):
        self._sprites.draw(pixelated=True)

    def draw_grid(self, line_width=1.0):
        arcade.draw_lines(self._grid_points, GRID_COLOR, line_width)
