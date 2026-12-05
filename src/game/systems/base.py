"""Base class for simulation systems."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.game.state import GameState


class System:
    """One step of the simulation; Game calls update() on every system each tick."""

    def update(self, state: GameState, delta_time: float) -> None:
        raise NotImplementedError
