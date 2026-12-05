"""Base grid layer shared by terrain, deposits, buildings, corrosion and heat."""

import math
from collections.abc import Iterator
from typing import Generic, TypeVar

from src.world.observable import Observable

T = TypeVar("T")
Cell = tuple[int, int]


class Layer(Observable, Generic[T]):
    """A cols x rows matrix of optional values that notifies listeners on changes.

    Listeners receive (x, y, value) after every set() or notify(). Empty cells hold
    None unless the layer is created with another fill value.
    """

    def __init__(self, cols: int, rows: int, fill: T | None = None) -> None:
        super().__init__()
        self.cols = cols
        self.rows = rows
        self._cells: list[list[T | None]] = [[fill] * cols for _ in range(rows)]

    def in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) lies inside the layer."""
        return 0 <= x < self.cols and 0 <= y < self.rows

    def get(self, x: int, y: int) -> T | None:
        """Return the value at (x, y), or None outside the layer."""
        if not self.in_bounds(x, y):
            return None
        return self._cells[y][x]

    def set(self, x: int, y: int, value: T | None) -> None:
        """Store a value and notify listeners; raises IndexError outside the layer."""
        if not self.in_bounds(x, y):
            raise IndexError(f"cell ({x}, {y}) is out of bounds")
        self._store(x, y, value)
        self.notify(x, y)

    def _store(self, x: int, y: int, value: T | None) -> None:
        self._cells[y][x] = value

    def cells_around(self, x: int, y: int, radius: int) -> Iterator[tuple[int, int, float]]:
        """Yield (x, y, distance) for every in-bounds cell within a circular radius."""
        for cy in range(max(0, y - radius), min(self.rows, y + radius + 1)):
            for cx in range(max(0, x - radius), min(self.cols, x + radius + 1)):
                distance = math.dist((x, y), (cx, cy))
                if distance <= radius:
                    yield cx, cy, distance

    def notify(self, x: int, y: int) -> None:
        """Tell listeners that the cell changed, e.g. after an in-place edit."""
        self.emit(x, y, self._cells[y][x])

    def __getitem__(self, cell: Cell) -> T | None:
        x, y = cell
        return self.get(x, y)

    def __contains__(self, cell: Cell) -> bool:
        x, y = cell
        return self.in_bounds(x, y)

    def __iter__(self) -> Iterator[tuple[int, int, T]]:
        return self.occupied()

    def occupied(self) -> Iterator[tuple[int, int, T]]:
        """Yield (x, y, value) for every non-empty cell, row by row."""
        for y in range(self.rows):
            for x in range(self.cols):
                value = self._cells[y][x]
                if value is not None:
                    yield x, y, value
