import arcade
from arcade.types import Color

from src.ui.layer_renderer import TILE_SIZE, LayerRenderer

RANGE_COLOR = Color(240, 80, 160, 170)
ZONE_COLOR = Color(240, 80, 160, 70)
BLOCKED_COLOR = Color(220, 40, 40, 70)
RING_COLOR = (255, 150, 220)
RING_TIME = 0.5
RING_WIDTH = 3.0
RING_START = 0.3


def radius_pixels(cells):
    return (cells + 0.5) * TILE_SIZE


class AimRenderer(LayerRenderer):
    def __init__(self, world):
        super().__init__(world)
        self._rings = []

    def add_ring(self, x, y, radius):
        self._rings.append([x, y, radius, 0.0])

    def update(self, delta_time):
        for ring in self._rings:
            ring[3] += delta_time
        self._rings = [ring for ring in self._rings if ring[3] < RING_TIME]

    def draw(self, aiming, hover, line_width):
        if aiming is not None:
            self._draw_aim(aiming, hover, line_width)
        for x, y, radius, age in self._rings:
            progress = age / RING_TIME
            center_x, center_y = self.cell_center(x, y)
            size = radius_pixels(radius) * (RING_START + (1 - RING_START) * progress)
            color = Color(*RING_COLOR, int(255 * (1 - progress)))
            arcade.draw_circle_outline(center_x, center_y, size, color, RING_WIDTH)

    def _draw_aim(self, aiming, hover, line_width):
        emitter = self.world.buildings.get(*aiming)
        if emitter is None or not emitter.fires_pulse:
            return
        spec = emitter.spec
        center_x, center_y = self.cell_center(*aiming)
        arcade.draw_circle_outline(
            center_x, center_y, radius_pixels(spec.fire_range), RANGE_COLOR, line_width
        )
        if hover is None:
            return
        hover_x, hover_y = self.cell_center(*hover)
        color = ZONE_COLOR if emitter.in_range(*hover) else BLOCKED_COLOR
        arcade.draw_circle_filled(hover_x, hover_y, radius_pixels(spec.radius), color)
