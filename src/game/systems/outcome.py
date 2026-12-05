"""Outcome system: win and loss conditions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.game.systems.base import System

if TYPE_CHECKING:
    from src.game.state import GameState


class OutcomeSystem(System):
    """Ends the game: lost when no vital building survives, won on an objective."""

    def update(self, state: GameState, delta_time: float) -> None:
        buildings = [building for _, _, building in state.world.buildings]
        if not any(building.vital and not building.ruined for building in buildings):
            state.lose()
        elif any(building.objective_complete for building in buildings):
            state.win()
