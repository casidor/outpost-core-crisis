"""Removal of corrosion: core death, tentacle cuts and withering."""

from __future__ import annotations

import math
from collections import deque
from typing import TYPE_CHECKING

from src.balance import Corrosion
from src.game.corrosion.pathing import NEIGHBORS
from src.world.corrosion import Tentacle
from src.world.layer import Cell

if TYPE_CHECKING:
    from src.game.state import GameState
    from src.world.world import World


class CorrosionDecay:
    """Death of corrosion: destroyed cores, cut tentacles and withering cells."""

    def __init__(self, world: World) -> None:
        self.world = world

    def reap(self, state: GameState) -> None:
        """Remove destroyed cores and let their tentacles wither (shared cells survive)."""
        corrosion = self.world.corrosion
        for core in [core for core in corrosion.cores if core.destroyed]:
            corrosion.remove_core(core)
            owned = self._living_cells()
            for tentacle in core.tentacles:
                self._wither_all(tentacle.cells - owned)
            corrosion.wither(core.x, core.y)
            state.emit("core_destroyed", core)

    def _living_cells(self) -> set[Cell]:
        return {
            cell
            for core in self.world.corrosion.cores
            for tentacle in core.tentacles
            for cell in tentacle.cells
        }

    def check_cuts(self, tentacles: list[Tentacle]) -> list[int]:
        """Find tentacle parts no longer connected to their core after a pulse.

        Returns how many cells each cut-off head lost, one entry per cut tentacle.
        """
        lost = (self._check_cut(tentacle) for tentacle in tentacles)
        return [cells for cells in lost if cells is not None]

    def update(self, delta_time: float) -> None:
        """Shrink every withering cell."""
        corrosion = self.world.corrosion
        for x, y in corrosion.withering_cells():
            corrosion.weaken(x, y, Corrosion.WITHER_RATE * delta_time)

    def _check_cut(self, tentacle: Tentacle) -> int | None:
        """Wither cells cut off from the core; a cut-off head regrows from the cut.

        The head moves to the surviving cell nearest to where it was, so a shot at
        the tip costs the tentacle little, while a cut near the core sends it far back.
        Returns the number of lost cells if the head was cut off, otherwise None.
        """
        corrosion = self.world.corrosion
        core = (tentacle.core.x, tentacle.core.y)
        alive = {cell for cell in tentacle.cells if corrosion.infected(*cell)}
        connected = self._connected(core, alive)
        cut_off = alive - connected
        self._wither_all(cut_off)
        lost = len(tentacle.cells) - len(connected)
        tentacle.cells = connected
        if tentacle.head == core or tentacle.head in connected:
            return None
        if connected:
            head = tentacle.head
            cut = min(connected, key=lambda cell: math.dist(cell, head))
            tentacle.regrow_from(cut, Corrosion.REGROW_DELAY)
        else:
            tentacle.regrow(Corrosion.REGROW_DELAY)
        return lost

    def _connected(self, start: Cell, cells: set[Cell]) -> set[Cell]:
        """Breadth-first search: the part of cells reachable from start."""
        seen = {start}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for dx, dy in NEIGHBORS:
                cell = (x + dx, y + dy)
                if cell in cells and cell not in seen:
                    seen.add(cell)
                    queue.append(cell)
        return seen & cells

    def _wither_all(self, cells: set[Cell]) -> None:
        corrosion = self.world.corrosion
        for x, y in cells:
            corrosion.wither(x, y)
