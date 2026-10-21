class Layer:
    def __init__(self, cols, rows, fill=None):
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
        self._cells[y][x] = value
        
    def occupied(self):
        for y in range(self.rows):
            for x in range(self.cols):
                value = self._cells[y][x]
                if value is not None:
                    yield x, y, value