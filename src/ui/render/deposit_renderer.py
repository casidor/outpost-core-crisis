import arcade

from src.ui.graphics import sprites
from src.ui.graphics.sprite_layout import ORE_VARIANTS
from src.ui.render.layer_renderer import SpriteLayerRenderer

ORE_COLORS = {
    "iron": arcade.color.GOLD,
    "crystal": arcade.color.CYAN,
    "copper": arcade.color.EMERALD,
    "coal": arcade.color.SLATE_GRAY,
}
DEFAULT_ORE_COLOR = arcade.color.WHITE
DEPLETED_COLOR = arcade.color.DARK_GRAY


def deposit_color(deposit):
    if deposit.depleted:
        return DEPLETED_COLOR
    return ORE_COLORS.get(deposit.kind, DEFAULT_ORE_COLOR)


def deposit_texture(deposit, x, y):
    return sprites.deposit(
        deposit.kind, sprites.variant(x, y, ORE_VARIANTS), deposit.depleted
    )


class DepositRenderer(SpriteLayerRenderer):
    def __init__(self, world):
        super().__init__(world, world.deposits)

    def create_sprite(self, x, y, deposit):
        center_x, center_y = self.cell_center(x, y)
        return arcade.Sprite(
            deposit_texture(deposit, x, y), center_x=center_x, center_y=center_y
        )

    def update_sprite(self, sprite, deposit):
        x, y = self.cell_of(sprite)
        sprite.texture = deposit_texture(deposit, x, y)
