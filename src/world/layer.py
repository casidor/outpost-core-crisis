import math

from src.world.observable import Observable


class Layer(Observable):
    def __init__(self, cols, rows, fill=None):
        super().__init__()
        self.cols = cols
        self.rows = rows
        self._cells = [[fill] * cols for _ in range(rows)]

    def in_bounds(self, x, y):
        return 0 <= x < self.cols and 0 <= y < self.rows

    def get(self, x, y):
        if not self.in_bounds(x, y):
            return None
        return self._cells[y][x]

    def set(self, x, y, value):
        if not self.in_bounds(x, y):
            raise IndexError(f"cell ({x}, {y}) is out of bounds")
        self._store(x, y, value)
        self.notify(x, y)

    def _store(self, x, y, value):
        self._cells[y][x] = value

    def cells_around(self, x, y, radius):
        for cy in range(max(0, y - radius), min(self.rows, y + radius + 1)):
            for cx in range(max(0, x - radius), min(self.cols, x + radius + 1)):
                distance = math.dist((x, y), (cx, cy))
                if distance <= radius:
                    yield cx, cy, distance

    def notify(self, x, y):
        self.emit(x, y, self._cells[y][x])

    def __getitem__(self, cell):
        x, y = cell
        return self.get(x, y)

    def __contains__(self, cell):
        x, y = cell
        return self.in_bounds(x, y)

    def __iter__(self):
        return self.occupied()

    def occupied(self):
        for y in range(self.rows):
            for x in range(self.cols):
                value = self._cells[y][x]
                if value is not None:
                    yield x, y, value
