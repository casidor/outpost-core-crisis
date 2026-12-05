"""Coverage of dome shields used by corrosion pathing and damage."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from src.game.corrosion.pathing import NEIGHBORS
from src.world.buildings import Shield

if TYPE_CHECKING:
    from src.world.world import World

Cell = tuple[int, int]


class ShieldField:
    """Which cells active dome shields cover and which cells touch their edge.

    A cell covered by several domes belongs to the nearest one. Rebuilt only when
    the set of active shields changes.
    """

    def __init__(self, world: World) -> None:
        self.world = world
        self._cover: dict[Cell, Shield] = {}
        self._edges: dict[Shield, list[Cell]] = {}
        self._key: frozenset[Cell] = frozenset()

    def update(self) -> bool:
        """Rebuild coverage if active shields changed; return True if it did."""
        shields = [
            building
            for _, _, building in self.world.buildings
            if isinstance(building, Shield) and building.active
        ]
        key = frozenset((shield.x, shield.y) for shield in shields)
        if key == self._key:
            return False
        self._key = key
        self._rebuild(shields)
        return True

    @property
    def cover(self) -> dict[Cell, Shield]:
        return self._cover

    def covering(self, cell: Cell) -> Shield | None:
        return self._cover.get(cell)

    def crossing(self, a: Cell, b: Cell) -> Shield | None:
        """Return the shield whose border lies between neighbor cells a and b, if any."""
        inside_a = a in self._cover
        inside_b = b in self._cover
        if inside_a == inside_b:
            return None
        return self._cover[b] if inside_b else self._cover[a]

    def contacts(self, shield: Shield) -> list[Cell]:
        """Cells just outside a shield's border, where corrosion presses on it."""
        return self._edges.get(shield, [])

    @property
    def shields(self) -> list[Shield]:
        return list(self._edges)

    def _rebuild(self, shields: list[Shield]) -> None:
        self._cover = {}
        nearest: dict[Cell, float] = {}
        layer = self.world.buildings
        for shield in shields:
            for x, y, distance in layer.cells_around(shield.x, shield.y, shield.spec.radius):
                if distance < nearest.get((x, y), math.inf):
                    nearest[(x, y)] = distance
                    self._cover[(x, y)] = shield
        edges: dict[Shield, set[Cell]] = {shield: set() for shield in shields}
        for (x, y), owner in self._cover.items():
            for dx, dy in NEIGHBORS:
                cell = (x + dx, y + dy)
                if cell not in self._cover:
                    edges[owner].add(cell)
        self._edges = {shield: sorted(cells) for shield, cells in edges.items()}
