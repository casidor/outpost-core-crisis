"""Heat map: how strongly each cell attracts the virus."""

from __future__ import annotations

import math
from collections.abc import Iterable, Iterator
from typing import TYPE_CHECKING

from src.world.layer import Layer

if TYPE_CHECKING:
    from src.world.buildings.base import Building

HEAT_RADIUS = 6


def _stencil(radius: int) -> list[tuple[int, int, float]]:
    return [
        (dx, dy, 1 - math.dist((0, 0), (dx, dy)) / (radius + 1))
        for dy in range(-radius, radius + 1)
        for dx in range(-radius, radius + 1)
        if math.dist((0, 0), (dx, dy)) <= radius
    ]


STENCIL = _stencil(HEAT_RADIUS)


class HeatLayer(Layer[float]):
    """Sum of building heat spread over a circle that fades linearly with distance.

    Every building with heat > 0 adds heat * weight to the cells of STENCIL around it.
    total is the plain sum of building heat and drives the threat meter.
    revision grows on every real change so the pathing knows when to replan.
    """

    def __init__(self, cols: int, rows: int) -> None:
        super().__init__(cols, rows, fill=0.0)
        self.total = 0.0
        self.revision = 0

    def rebuild(self, buildings: Iterable[Building]) -> None:
        """Recompute the whole map from the current buildings."""
        cols, rows = self.cols, self.rows
        cells: list[list[float | None]] = [[0.0] * cols for _ in range(rows)]
        total = 0.0
        for building in buildings:
            heat = building.heat
            if heat <= 0:
                continue
            total += heat
            bx, by = building.x, building.y
            for dx, dy, weight in STENCIL:
                x, y = bx + dx, by + dy
                if 0 <= x < cols and 0 <= y < rows:
                    row = cells[y]
                    row[x] = (row[x] or 0.0) + heat * weight
        self.total = total
        if cells != self._cells:
            self._cells = cells
            self.revision += 1

    def occupied(self) -> Iterator[tuple[int, int, float]]:
        """Yield (x, y, heat) for every cell with heat above zero."""
        for y, row in enumerate(self._cells):
            for x, heat in enumerate(row):
                if heat is not None and heat > 0:
                    yield x, y, heat
