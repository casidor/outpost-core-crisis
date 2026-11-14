import arcade

from src.ui.layer_renderer import TILE_SIZE, SpriteLayerRenderer

INSET = 4
BUILDING_SIZE = TILE_SIZE - 2 * INSET


class BuildingRenderer(SpriteLayerRenderer):
    def __init__(self, world):
        super().__init__(world, world.buildings)

    def create_sprite(self, x, y, building):
        center_x, center_y = self.cell_center(x, y)
        return arcade.SpriteSolidColor(
            BUILDING_SIZE, BUILDING_SIZE, center_x=center_x, center_y=center_y
        )

    def update_sprite(self, sprite, building):
        sprite.color = building.spec.color
