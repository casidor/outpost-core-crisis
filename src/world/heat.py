import math

from src.world.layer import Layer

HEAT_RADIUS = 6


def _stencil(radius: int) -> list[tuple[int, int, float]]:
    return [
        (dx, dy, 1 - math.dist((0, 0), (dx, dy)) / (radius + 1))
        for dy in range(-radius, radius + 1)
        for dx in range(-radius, radius + 1)
        if math.dist((0, 0), (dx, dy)) <= radius
    ]


STENCIL = _stencil(HEAT_RADIUS)


class HeatLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows, fill=0.0)
        self.total = 0.0
        self.revision = 0

    def rebuild(self, buildings) -> None:
        cols, rows = self.cols, self.rows
        cells = [[0.0] * cols for _ in range(rows)]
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
                    cells[y][x] += heat * weight
        self.total = total
        if cells != self._cells:
            self._cells = cells
            self.revision += 1

    def occupied(self):
        for y, row in enumerate(self._cells):
            for x, heat in enumerate(row):
                if heat > 0:
                    yield x, y, heat
