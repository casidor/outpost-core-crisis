from src.world.layer import Layer

START_INTENSITY = 0.1
MAX_INTENSITY = 1.0


class CorrosionLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows)
        self._infected = set()

    def _store(self, x, y, value):
        super()._store(x, y, value)
        if value is None:
            self._infected.discard((x, y))
        else:
            self._infected.add((x, y))

    def infected(self, x, y):
        return (x, y) in self._infected

    def intensity(self, x, y):
        value = self.get(x, y)
        return 0.0 if value is None else value

    def infect(self, x, y, intensity=START_INTENSITY):
        if not self.infected(x, y):
            self.set(x, y, intensity)

    def grow(self, x, y, amount):
        self._cells[y][x] = min(MAX_INTENSITY, self._cells[y][x] + amount)

    def clean(self, x, y):
        if self.infected(x, y):
            self.set(x, y, None)

    def __len__(self):
        return len(self._infected)

    def occupied(self):
        for x, y in list(self._infected):
            yield x, y, self._cells[y][x]
