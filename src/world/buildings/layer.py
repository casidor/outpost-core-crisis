"""Layer of buildings with a fast index of occupied cells."""

from collections.abc import Iterator

from src.world.buildings.base import Building
from src.world.layer import Layer


class BuildingLayer(Layer[Building]):
    """Buildings on the field; ruins stay here until demolished.

    Keeps a dict of occupied cells so iterating buildings does not scan the whole map.
    """

    def __init__(self, cols: int, rows: int) -> None:
        super().__init__(cols, rows)
        self._buildings: dict[tuple[int, int], Building] = {}

    def _store(self, x: int, y: int, value: Building | None) -> None:
        super()._store(x, y, value)
        if value is None:
            self._buildings.pop((x, y), None)
        else:
            self._buildings[(x, y)] = value

    def __len__(self) -> int:
        return len(self._buildings)

    def occupied(self) -> Iterator[tuple[int, int, Building]]:
        """Yield (x, y, building) for every building, ruins included."""
        for (x, y), building in list(self._buildings.items()):
            yield x, y, building
