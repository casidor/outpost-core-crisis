import arcade

from src.ui.layer_renderer import TILE_SIZE, SpriteLayerRenderer

ORE_COLORS = {
    "iron": arcade.color.GOLD,
    "crystal": arcade.color.CYAN,
}
DEFAULT_ORE_COLOR = arcade.color.WHITE
DEPLETED_COLOR = arcade.color.DARK_GRAY
ORE_RADIUS = int(TILE_SIZE * 0.3)


def deposit_color(deposit):
    if deposit.depleted:
        return DEPLETED_COLOR
    return ORE_COLORS.get(deposit.kind, DEFAULT_ORE_COLOR)


class DepositRenderer(SpriteLayerRenderer):
    def __init__(self, world):
        super().__init__(world, world.deposits)

    def create_sprite(self, x, y, deposit):
        center_x, center_y = self.cell_center(x, y)
        return arcade.SpriteCircle(
            ORE_RADIUS, arcade.color.WHITE, center_x=center_x, center_y=center_y
        )

    def update_sprite(self, sprite, deposit):
        sprite.color = deposit_color(deposit)
