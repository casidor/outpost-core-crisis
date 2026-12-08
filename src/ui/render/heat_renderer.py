"""Heat overlay: cells tinted from yellow (cool) to red (hot)."""

import arcade

from src.ui.render.layer_renderer import TILE_SIZE, LayerRenderer
from src.world.world import World

HEAT_FULL = 8.0
COLD = (255, 220, 60)
HOT = (230, 40, 30)
MIN_ALPHA = 40
MAX_ALPHA = 160


def heat_color(heat: float) -> arcade.types.Color:
    """Blend COLD to HOT and fade in as heat approaches HEAT_FULL."""
    level = min(1.0, heat / HEAT_FULL)
    red, green, blue = (int(cold + (hot - cold) * level) for cold, hot in zip(COLD, HOT))
    alpha = int(MIN_ALPHA + (MAX_ALPHA - MIN_ALPHA) * level)
    return arcade.types.Color(red, green, blue, alpha)


class HeatRenderer(LayerRenderer):
    """Rebuilt only when the heat layer's revision changes."""

    def __init__(self, world: World) -> None:
        super().__init__(world)
        self._heat = world.heat
        self._sprites: arcade.SpriteList[arcade.SpriteSolidColor] = arcade.SpriteList()
        self._revision: int | None = None

    def _rebuild(self) -> None:
        self._sprites.clear()
        for x, y, heat in self._heat.occupied():
            center_x, center_y = self.cell_center(x, y)
            sprite = arcade.SpriteSolidColor(
                TILE_SIZE, TILE_SIZE, center_x=center_x, center_y=center_y
            )
            sprite.color = heat_color(heat)
            self._sprites.append(sprite)
        self._revision = self._heat.revision

    def draw(self) -> None:
        if self._revision != self._heat.revision:
            self._rebuild()
        self._sprites.draw()
