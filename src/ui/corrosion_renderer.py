import arcade

from src.ui.layer_renderer import TILE_SIZE, SpriteLayerRenderer

CORROSION_COLOR = (110, 30, 140)
MIN_ALPHA = 70
MAX_ALPHA = 210
REFRESH_INTERVAL = 0.25


def corrosion_color(intensity):
    alpha = int(MIN_ALPHA + (MAX_ALPHA - MIN_ALPHA) * intensity)
    return arcade.types.Color(*CORROSION_COLOR, alpha)


class CorrosionRenderer(SpriteLayerRenderer):
    def __init__(self, world):
        super().__init__(world, world.corrosion)
        self._refresh_left = 0.0

    def create_sprite(self, x, y, intensity):
        center_x, center_y = self.cell_center(x, y)
        return arcade.SpriteSolidColor(
            TILE_SIZE, TILE_SIZE, center_x=center_x, center_y=center_y
        )

    def update_sprite(self, sprite, intensity):
        sprite.color = corrosion_color(intensity)

    def update(self, delta_time):
        self._refresh_left -= delta_time
        if self._refresh_left <= 0:
            self.refresh_all()
            self._refresh_left = REFRESH_INTERVAL
