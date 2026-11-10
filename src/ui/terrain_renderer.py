import arcade

from src.ui.layer_renderer import TILE_SIZE, LayerRenderer
from src.world.terrain import TILE_TYPES

TILE_COLORS = {
    TILE_TYPES["ground"]: arcade.color.DARK_GREEN,
    TILE_TYPES["rock"]: arcade.color.GRAY,
}
UNKNOWN_COLOR = arcade.color.BLACK
GRID_COLOR = arcade.color.DIM_GRAY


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
                    arcade.SpriteSolidColor(
                        TILE_SIZE,
                        TILE_SIZE,
                        center_x=center_x,
                        center_y=center_y,
                        color=tile_color(world.terrain.get(x, y)),
                    )
                )
        self._grid_points = self._build_grid_points()

    def _build_grid_points(self):
        width = self.world.cols * TILE_SIZE
        height = self.world.rows * TILE_SIZE
        points = []
        for col in range(self.world.cols + 1):
            points += [(col * TILE_SIZE, 0), (col * TILE_SIZE, height)]
        for row in range(self.world.rows + 1):
            points += [(0, row * TILE_SIZE), (width, row * TILE_SIZE)]
        return points

    def update_tile(self, x, y):
        tile = self.world.terrain.get(x, y)
        self._sprites[y * self.world.cols + x].color = tile_color(tile)

    def draw(self):
        self._sprites.draw()

    def draw_grid(self, line_width=1.0):
        arcade.draw_lines(self._grid_points, GRID_COLOR, line_width)