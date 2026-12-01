from src.balance import Corrosion
from src.world.entity import Damageable, GridEntity
from src.world.layer import Layer

START_INTENSITY = 0.1
MAX_INTENSITY = 1.0


class CorrosionCore(Damageable, GridEntity):
    def __init__(self, x: int, y: int, power: float = 1.0) -> None:
        super().__init__(x=x, y=y, max_hp=Corrosion.CORE_HP * power)
        self.power = power
        self.tentacles = []

    def __str__(self):
        return f"Ядро корозії ({self.x}, {self.y})"


class Tentacle:
    def __init__(self, core):
        self.core = core
        self.head = (core.x, core.y)
        self.cells = set()
        self.target = None
        self.travelled = 0.0
        self.step_timer = 0.0
        self.regrow_timer = 0.0

    def regrow(self, delay):
        self.head = (self.core.x, self.core.y)
        self.travelled = 0.0
        self.step_timer = 0.0
        self.regrow_timer = delay


class CorrosionLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows)
        self._infected = set()
        self._withering = set()
        self.cores = []

    def _store(self, x, y, value):
        super()._store(x, y, value)
        if value is None:
            self._infected.discard((x, y))
            self._withering.discard((x, y))
        else:
            self._infected.add((x, y))

    def infected(self, x, y):
        return (x, y) in self._infected

    def infected_cells(self) -> set[tuple[int, int]]:
        return set(self._infected)

    def intensity(self, x, y):
        value = self.get(x, y)
        return 0.0 if value is None else value

    def withering(self, x, y):
        return (x, y) in self._withering

    def infect(self, x, y, intensity=START_INTENSITY):
        if self.infected(x, y):
            self._withering.discard((x, y))
        else:
            self.set(x, y, intensity)

    def wither(self, x, y):
        if self.infected(x, y):
            self._withering.add((x, y))

    def growing(self):
        for x, y in list(self._infected - self._withering):
            yield x, y, self._cells[y][x]

    def withering_cells(self):
        return list(self._withering)

    def grow(self, x, y, amount):
        self._cells[y][x] = min(MAX_INTENSITY, self._cells[y][x] + amount)

    def weaken(self, x, y, amount):
        if not self.infected(x, y):
            return
        value = self._cells[y][x] - amount
        if value <= 0:
            self.set(x, y, None)
        else:
            self._cells[y][x] = value

    def add_core(self, core):
        self.cores.append(core)
        self.set(core.x, core.y, MAX_INTENSITY)

    def remove_core(self, core):
        self.cores.remove(core)

    def core_at(self, x, y):
        for core in self.cores:
            if (core.x, core.y) == (x, y):
                return core
        return None

    def head_at(self, x, y):
        return any(
            tentacle.head == (x, y) for core in self.cores for tentacle in core.tentacles
        )

    def clean(self, x, y):
        if self.infected(x, y):
            self.set(x, y, None)

    def __len__(self):
        return len(self._infected)

    def occupied(self):
        for x, y in list(self._infected):
            yield x, y, self._cells[y][x]
