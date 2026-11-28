import arcade

from src.ui.layer_renderer import TILE_SIZE, LayerRenderer

CORE_COLOR = (60, 10, 80)
CORE_OUTLINE = (200, 90, 240)
CORE_RADIUS = TILE_SIZE * 0.6
OUTLINE_WIDTH = 2.0
HEAD_COLOR = (230, 120, 255)
HEAD_RADIUS = TILE_SIZE * 0.25


class CoreRenderer(LayerRenderer):
    def draw(self):
        for core in self.world.corrosion.cores:
            x, y = self.cell_center(core.x, core.y)
            arcade.draw_circle_filled(x, y, CORE_RADIUS, CORE_COLOR)
            arcade.draw_circle_outline(x, y, CORE_RADIUS, CORE_OUTLINE, OUTLINE_WIDTH)
            for tentacle in core.tentacles:
                head_x, head_y = self.cell_center(*tentacle.head)
                arcade.draw_circle_filled(head_x, head_y, HEAD_RADIUS, HEAD_COLOR)
