from src.world.layer import Layer

HEAT_RADIUS = 6


class HeatLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows, fill=0.0)
        self.total = 0.0
        self.revision = 0

    def rebuild(self, buildings):
        cells = [[0.0] * self.cols for _ in range(self.rows)]
        total = 0.0
        for building in buildings:
            heat = building.heat
            if heat <= 0:
                continue
            total += heat
            for x, y, distance in self.cells_around(building.x, building.y, HEAT_RADIUS):
                cells[y][x] += heat * (1 - distance / (HEAT_RADIUS + 1))
        self.total = total
        if cells != self._cells:
            self._cells = cells
            self.revision += 1

    def occupied(self):
        for y, row in enumerate(self._cells):
            for x, heat in enumerate(row):
                if heat > 0:
                    yield x, y, heat
