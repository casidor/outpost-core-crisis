import arcade

from src.ui.layer_renderer import TILE_SIZE, SpriteLayerRenderer

INSET = 4
BUILDING_SIZE = TILE_SIZE - 2 * INSET
UNPOWERED_BRIGHTNESS = 0.4
DISABLED_BRIGHTNESS = 0.2


def brightness(building):
    if not building.enabled:
        return DISABLED_BRIGHTNESS
    if building.network is None and not building.is_node:
        return UNPOWERED_BRIGHTNESS
    if building.spec.power_use > 0:
        return UNPOWERED_BRIGHTNESS + (1 - UNPOWERED_BRIGHTNESS) * building.power
    return 1.0


def building_color(building):
    factor = brightness(building)
    red, green, blue = building.spec.color
    return arcade.types.Color(int(red * factor), int(green * factor), int(blue * factor))


class BuildingRenderer(SpriteLayerRenderer):
    def __init__(self, world):
        super().__init__(world, world.buildings)

    def create_sprite(self, x, y, building):
        center_x, center_y = self.cell_center(x, y)
        return arcade.SpriteSolidColor(
            BUILDING_SIZE, BUILDING_SIZE, center_x=center_x, center_y=center_y
        )

    def update_sprite(self, sprite, building):
        sprite.color = building_color(building)
