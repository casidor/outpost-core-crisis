from src.balance import Corrosion
from src.world.entity import Damageable, GridEntity, StateData
from src.world.layer import Layer

START_INTENSITY = 0.1
MAX_INTENSITY = 1.0


def damage_rate(intensity: float, head: bool) -> float:
    if head:
        return Corrosion.HEAD_DAMAGE
    return Corrosion.TRAIL_DAMAGE * intensity


def _cell(value: list[int]) -> tuple[int, int]:
    x, y = value
    return x, y


class CorrosionCore(Damageable, GridEntity):
    def __init__(self, x: int, y: int, power: float = 1.0) -> None:
        super().__init__(x=x, y=y, max_hp=Corrosion.CORE_HP * power)
        self.power = power
        self.tentacles: list[Tentacle] = []

    def to_dict(self) -> StateData:
        return {
            "x": self.x,
            "y": self.y,
            "power": self.power,
            **super().to_dict(),
            "tentacles": [tentacle.to_dict() for tentacle in self.tentacles],
        }

    @classmethod
    def from_dict(cls, data: StateData) -> "CorrosionCore":
        core = cls(data["x"], data["y"], data["power"])
        core.restore(data)
        core.tentacles = [Tentacle.from_dict(core, item) for item in data["tentacles"]]
        return core

    def empower(self, amount: float, limit: float) -> bool:
        if self.power >= limit:
            return False
        self.power = min(limit, self.power + amount)
        self.max_hp = Corrosion.CORE_HP * self.power
        self.hp = self.max_hp
        return True

    def __str__(self):
        return f"Ядро корозії ({self.x}, {self.y})"


class Tentacle:
    def __init__(self, core):
        self.core = core
        self.head = (core.x, core.y)
        self.cells: set[tuple[int, int]] = set()
        self.target: tuple[int, int] | None = None
        self.travelled = 0.0
        self.step_timer = 0.0
        self.regrow_timer = 0.0

    def to_dict(self) -> StateData:
        return {
            "head": list(self.head),
            "cells": [list(cell) for cell in sorted(self.cells)],
            "target": None if self.target is None else list(self.target),
            "travelled": self.travelled,
            "step_timer": self.step_timer,
            "regrow_timer": self.regrow_timer,
        }

    @classmethod
    def from_dict(cls, core: CorrosionCore, data: StateData) -> "Tentacle":
        tentacle = cls(core)
        tentacle.head = _cell(data["head"])
        tentacle.cells = {_cell(cell) for cell in data["cells"]}
        target = data["target"]
        tentacle.target = None if target is None else _cell(target)
        tentacle.travelled = data["travelled"]
        tentacle.step_timer = data["step_timer"]
        tentacle.regrow_timer = data["regrow_timer"]
        return tentacle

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
        self.cores: list[CorrosionCore] = []
        self.started = False

    def to_dict(self) -> StateData:
        return {
            "started": self.started,
            "cells": [[x, y, intensity] for x, y, intensity in sorted(self.occupied())],
            "withering": [list(cell) for cell in sorted(self._withering)],
            "cores": [core.to_dict() for core in self.cores],
        }

    def restore(self, data: StateData) -> None:
        self.started = data["started"]
        for x, y, intensity in data["cells"]:
            self.set(x, y, intensity)
        for x, y in data["withering"]:
            self.wither(x, y)
        self.cores = [CorrosionCore.from_dict(item) for item in data["cores"]]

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
        return (x, y) in self.head_cells()

    def head_cells(self) -> set[tuple[int, int]]:
        return {tentacle.head for core in self.cores for tentacle in core.tentacles}

    def clean(self, x, y):
        if self.infected(x, y):
            self.set(x, y, None)

    def __len__(self):
        return len(self._infected)

    def occupied(self):
        for x, y in list(self._infected):
            yield x, y, self._cells[y][x]
