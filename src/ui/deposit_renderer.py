import arcade

from src.ui.layer_renderer import TILE_SIZE, LayerRenderer

ORE_COLORS = {
    "iron": arcade.color.GOLD,
    "crystal": arcade.color.CYAN,
}
DEFAULT_ORE_COLOR = arcade.color.WHITE
DEPLETED_COLOR = arcade.color.DARK_GRAY
ORE_RADIUS = TILE_SIZE * 0.3


class DepositRenderer(LayerRenderer):
    def draw(self):
        for x, y, deposit in self.world.deposits.occupied():
            center_x, center_y = self.cell_center(x, y)
            if deposit.depleted:
                color = DEPLETED_COLOR
            else:
                color = ORE_COLORS.get(deposit.kind, DEFAULT_ORE_COLOR)
            arcade.draw_circle_filled(center_x, center_y, ORE_RADIUS, color)