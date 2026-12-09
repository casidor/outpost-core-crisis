"""Corrosion layer: infected cells, corrosion cores and their tentacles."""

from collections.abc import Iterator

from src.balance import Corrosion
from src.world.entity import Damageable, GridEntity, StateData
from src.world.layer import Cell, Layer

START_INTENSITY = 0.1
MAX_INTENSITY = 1.0


def damage_rate(intensity: float, head: bool) -> float:
    """HP per second a building loses on a corrosion cell.

    A tentacle head hits with a flat HEAD_DAMAGE; the trail behind it erodes with
    TRAIL_DAMAGE scaled by how mature (intense) the cell is.
    """
    if head:
        return Corrosion.HEAD_DAMAGE
    return Corrosion.TRAIL_DAMAGE * intensity


def _cell(value: list[int]) -> Cell:
    x, y = value
    return x, y


class CorrosionCore(Damageable, GridEntity):
    """Source of corrosion that grows tentacles; power scales its HP and speed."""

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
        """Raise power by amount up to limit and fully heal; False if already at limit."""
        if self.power >= limit:
            return False
        self.power = min(limit, self.power + amount)
        self.max_hp = Corrosion.CORE_HP * self.power
        self.hp = self.max_hp
        return True

    def __str__(self) -> str:
        return f"Ядро корозії ({self.x}, {self.y})"


class Tentacle:
    """A path of infected cells growing from a core toward a target building.

    head is the moving tip, cells are the cells this tentacle infected, travelled and
    the remaining path length decide its width (it tapers toward the head).
    After a cut it waits regrow_timer seconds and starts again from the core.
    """

    def __init__(self, core: CorrosionCore) -> None:
        self.core = core
        self.head = (core.x, core.y)
        self.cells: set[Cell] = set()
        self.target: Cell | None = None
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

    def regrow(self, delay: float) -> None:
        """Move the head back to the core and wait delay seconds before growing."""
        self.regrow_from((self.core.x, self.core.y), delay)
        self.travelled = 0.0

    def regrow_from(self, cell: Cell, delay: float) -> None:
        """Move the head to cell (where it was cut) and wait delay seconds before growing."""
        self.head = cell
        self.step_timer = 0.0
        self.regrow_timer = delay


class CorrosionLayer(Layer[float]):
    """Infection intensity (0..1] per cell plus the living cores.

    Cells grow toward MAX_INTENSITY; withering cells shrink until they disappear.
    started is set once the first core has appeared.
    """

    def __init__(self, cols: int, rows: int) -> None:
        super().__init__(cols, rows)
        self._infected: set[Cell] = set()
        self._withering: set[Cell] = set()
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

    def _store(self, x: int, y: int, value: float | None) -> None:
        super()._store(x, y, value)
        if value is None:
            self._infected.discard((x, y))
            self._withering.discard((x, y))
        else:
            self._infected.add((x, y))

    def infected(self, x: int, y: int) -> bool:
        return (x, y) in self._infected

    def infected_cells(self) -> set[Cell]:
        """Return a copy of all infected cells."""
        return set(self._infected)

    def intensity(self, x: int, y: int) -> float:
        """Return the infection level of a cell, 0 if clean."""
        value = self.get(x, y)
        return 0.0 if value is None else value

    def withering(self, x: int, y: int) -> bool:
        return (x, y) in self._withering

    def infect(self, x: int, y: int, intensity: float = START_INTENSITY) -> None:
        """Infect a clean cell, or stop an infected cell from withering."""
        if self.infected(x, y):
            self._withering.discard((x, y))
        else:
            self.set(x, y, intensity)

    def wither(self, x: int, y: int) -> None:
        """Mark an infected cell as dying; it shrinks every tick until it is gone."""
        if self.infected(x, y):
            self._withering.add((x, y))

    def growing(self) -> Iterator[tuple[int, int, float]]:
        """Yield (x, y, intensity) for infected cells that are not withering."""
        for x, y in list(self._infected - self._withering):
            yield x, y, self.intensity(x, y)

    def withering_cells(self) -> list[Cell]:
        return list(self._withering)

    def grow(self, x: int, y: int, amount: float) -> None:
        """Raise the intensity of an infected cell, capped at MAX_INTENSITY."""
        self._cells[y][x] = min(MAX_INTENSITY, self.intensity(x, y) + amount)

    def weaken(self, x: int, y: int, amount: float) -> None:
        """Lower the intensity of a cell and clean it when it reaches zero."""
        if not self.infected(x, y):
            return
        value = self.intensity(x, y) - amount
        if value <= 0:
            self.set(x, y, None)
        else:
            self._cells[y][x] = value

    def add_core(self, core: CorrosionCore) -> None:
        """Register a core and fully infect its cell."""
        self.cores.append(core)
        self.set(core.x, core.y, MAX_INTENSITY)

    def remove_core(self, core: CorrosionCore) -> None:
        self.cores.remove(core)

    def core_at(self, x: int, y: int) -> CorrosionCore | None:
        for core in self.cores:
            if (core.x, core.y) == (x, y):
                return core
        return None

    def head_at(self, x: int, y: int) -> bool:
        return (x, y) in self.head_cells()

    def head_cells(self) -> set[Cell]:
        """Return the cells where tentacle heads currently are."""
        return {tentacle.head for core in self.cores for tentacle in core.tentacles}

    def clean(self, x: int, y: int) -> None:
        if self.infected(x, y):
            self.set(x, y, None)

    def __len__(self) -> int:
        return len(self._infected)

    def occupied(self) -> Iterator[tuple[int, int, float]]:
        """Yield (x, y, intensity) for every infected cell."""
        for x, y in list(self._infected):
            yield x, y, self.intensity(x, y)
