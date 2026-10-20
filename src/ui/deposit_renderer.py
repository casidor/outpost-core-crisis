import arcade

from src.ui.layer_renderer import TILE_SIZE, LayerRenderer

ORE_COLOR = arcade.color.GOLD
DEPLETED_COLOR = arcade.color.DARK_GRAY
ORE_RADIUS = TILE_SIZE * 0.3


class DepositRenderer(LayerRenderer):
    def draw(self):
        for x, y, deposit in self.world.deposits.all():
            center_x, center_y = self.cell_center(x, y)
            color = DEPLETED_COLOR if deposit.depleted else ORE_COLOR
            arcade.draw_circle_filled(center_x, center_y, ORE_RADIUS, color)