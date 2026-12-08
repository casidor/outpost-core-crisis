"""Pulse aiming: emitter range, target zone, and expanding rings after a shot."""

from dataclasses import dataclass

import arcade
from arcade.types import Color

from src.ui.render.area import Area, cells_in_radius
from src.ui.render.layer_renderer import TILE_SIZE, LayerRenderer
from src.world.buildings import PulseEmitter
from src.world.layer import Cell
from src.world.world import World

RANGE_EDGE = Color(240, 80, 160, 170)
ZONE_FILL = Color(240, 80, 160, 70)
ZONE_EDGE = Color(255, 150, 220, 200)
BLOCKED_FILL = Color(220, 40, 40, 70)
BLOCKED_EDGE = Color(255, 90, 90, 200)
RING_COLOR = (255, 150, 220)
RING_TIME = 0.5
RING_WIDTH = 3.0
RING_START = 0.3


@dataclass
class _Ring:
    """A fading circle drawn where a pulse hit; age grows until RING_TIME."""

    x: int
    y: int
    radius: float
    age: float = 0.0


class AimRenderer(LayerRenderer):
    """While a pulse emitter aims: its range and the zone under the cursor."""

    def __init__(self, world: World) -> None:
        super().__init__(world)
        self._rings: list[_Ring] = []
        self._range = Area(edge=RANGE_EDGE)
        self._zone = Area(ZONE_FILL, ZONE_EDGE)
        self._key: tuple[Cell, Cell | None] | None = None
        self._range_for: Cell | None = None

    def add_ring(self, x: int, y: int, radius: float) -> None:
        """Start a ring animation at a pulse impact."""
        self._rings.append(_Ring(x, y, radius))

    def update(self, delta_time: float) -> None:
        for ring in self._rings:
            ring.age += delta_time
        self._rings = [ring for ring in self._rings if ring.age < RING_TIME]

    def draw(
        self,
        aiming: tuple[int, int] | None,
        hover: tuple[int, int] | None,
        line_width: float,
    ) -> None:
        if aiming is not None:
            self._draw_aim(aiming, hover, line_width)
        for ring in self._rings:
            progress = ring.age / RING_TIME
            center_x, center_y = self.cell_center(ring.x, ring.y)
            scale = RING_START + (1 - RING_START) * progress
            size = (ring.radius + 0.5) * TILE_SIZE * scale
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
