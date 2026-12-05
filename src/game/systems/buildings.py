"""Building system: per-tick building updates."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.game.systems.base import System

if TYPE_CHECKING:
    from src.game.state import GameState


class BuildingSystem(System):
    """Runs every operational building and puts what it produced into the stock."""

    def update(self, state: GameState, delta_time: float) -> None:
        for _, _, building in state.world.buildings.occupied():
            if building.operational:
                state.stock.add(building.update(state.world, delta_time))
