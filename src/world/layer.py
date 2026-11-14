class Layer:
    def __init__(self, cols, rows, fill=None):
        self.cols = cols
        self.rows = rows
        self._cells = [[fill] * cols for _ in range(rows)]
        self._listeners = []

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

    def subscribe(self, callback):
        self._listeners.append(callback)

    def notify(self, x, y):
        value = self._cells[y][x]
        for callback in self._listeners:
            callback(x, y, value)

    def occupied(self):
        for y in range(self.rows):
            for x in range(self.cols):
                value = self._cells[y][x]
                if value is not None:
                    yield x, y, value
