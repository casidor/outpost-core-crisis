import arcade

from src.ui.render.layer_renderer import TILE_SIZE, LayerRenderer

HEAT_FULL = 8.0
COLD = (255, 220, 60)
HOT = (230, 40, 30)
MIN_ALPHA = 40
MAX_ALPHA = 160


def heat_color(heat):
    level = min(1.0, heat / HEAT_FULL)
    red, green, blue = (int(cold + (hot - cold) * level) for cold, hot in zip(COLD, HOT))
    alpha = int(MIN_ALPHA + (MAX_ALPHA - MIN_ALPHA) * level)
    return arcade.types.Color(red, green, blue, alpha)


class HeatRenderer(LayerRenderer):
    def __init__(self, world):
        super().__init__(world)
        self._heat = world.heat
        self._sprites = arcade.SpriteList()
        self._revision = None

    def _rebuild(self):
        self._sprites.clear()
        for x, y, heat in self._heat.occupied():
            center_x, center_y = self.cell_center(x, y)
            sprite = arcade.SpriteSolidColor(
                TILE_SIZE, TILE_SIZE, center_x=center_x, center_y=center_y
            )
            sprite.color = heat_color(heat)
            self._sprites.append(sprite)
        self._revision = self._heat.revision

    def draw(self):
        if self._revision != self._heat.revision:
            self._rebuild()
        self._sprites.draw()
