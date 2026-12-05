"""Heat system: keeps the heat map in sync with buildings."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.game.systems.base import System

if TYPE_CHECKING:
    from src.game.state import GameState
    from src.world.world import World

HEAT_REFRESH = 0.5


class HeatSystem(System):
    """Rebuilds the heat map every HEAT_REFRESH seconds if any building heat changed."""

    def __init__(self, world: World) -> None:
        self.world = world
        self._sources: tuple[tuple[int, int, float], ...] | None = None
        self._timer = 0.0

    def update(self, state: GameState, delta_time: float) -> None:
        self._timer -= delta_time
        if self._timer > 0:
            return
        self._timer = HEAT_REFRESH
        buildings = [building for _, _, building in self.world.buildings.occupied()]
        sources = tuple((building.x, building.y, building.heat) for building in buildings)
        if sources == self._sources:
            return
        self._sources = sources
        self.world.heat.rebuild(buildings)
