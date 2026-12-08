import arcade
from arcade.types import Color

from src.ui.render.area import Area, cells_in_radius
from src.ui.render.layer_renderer import TILE_SIZE, LayerRenderer
from src.world.buildings import PulseEmitter

RANGE_EDGE = Color(240, 80, 160, 170)
ZONE_FILL = Color(240, 80, 160, 70)
ZONE_EDGE = Color(255, 150, 220, 200)
BLOCKED_FILL = Color(220, 40, 40, 70)
BLOCKED_EDGE = Color(255, 90, 90, 200)
RING_COLOR = (255, 150, 220)
RING_TIME = 0.5
RING_WIDTH = 3.0
RING_START = 0.3


class AimRenderer(LayerRenderer):
    def __init__(self, world):
        super().__init__(world)
        self._rings = []
        self._range = Area(edge=RANGE_EDGE)
        self._zone = Area(ZONE_FILL, ZONE_EDGE)
        self._key = None
        self._range_for = None

    def add_ring(self, x, y, radius):
        self._rings.append([x, y, radius, 0.0])

    def update(self, delta_time):
        for ring in self._rings:
            ring[3] += delta_time
        self._rings = [ring for ring in self._rings if ring[3] < RING_TIME]

    def draw(
        self,
        aiming: tuple[int, int] | None,
        hover: tuple[int, int] | None,
        line_width: float,
    ) -> None:
        if aiming is not None:
            self._draw_aim(aiming, hover, line_width)
        for x, y, radius, age in self._rings:
            progress = age / RING_TIME
            center_x, center_y = self.cell_center(x, y)
            size = (radius + 0.5) * TILE_SIZE * (RING_START + (1 - RING_START) * progress)
            color = Color(*RING_COLOR, int(255 * (1 - progress)))
            arcade.draw_circle_outline(center_x, center_y, size, color, RING_WIDTH)

    def _draw_aim(
        self, aiming: tuple[int, int], hover: tuple[int, int] | None, line_width: float
    ) -> None:
        emitter = self.world.buildings.get(*aiming)
        if not isinstance(emitter, PulseEmitter):
            return
        self._sync(emitter, aiming, hover)
        self._range.draw(line_width)
        if hover is not None:
            self._zone.draw(line_width)

    def _sync(
        self, emitter: PulseEmitter, aiming: tuple[int, int], hover: tuple[int, int] | None
    ) -> None:
        key = (aiming, hover)
        if key == self._key:
            return
        self._key = key
        if aiming != self._range_for:
            self._range_for = aiming
            self._range.build(cells_in_radius(self.world, *aiming, emitter.spec.fire_range))
        if hover is None:
            self._zone.clear()
            return
        cells = cells_in_radius(self.world, *hover, emitter.spec.radius)
        if emitter.in_range(*hover):
            self._zone.build(cells, ZONE_FILL, ZONE_EDGE)
        else:
            self._zone.build(cells, BLOCKED_FILL, BLOCKED_EDGE)
