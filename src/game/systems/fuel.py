"""Fuel system: feeds fuel generators from the stock."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.game.systems.base import System
from src.world.buildings import FuelGenerator

if TYPE_CHECKING:
    from src.game.state import GameState


class FuelSystem(System):
    """Gives every operational fuel generator with an empty firebox one unit of fuel.

    Fuel comes from the shared stock, so the generator must be in a network with
    storage; without fuel in stock it stops and shows why in the inspector.
    """

    def update(self, state: GameState, delta_time: float) -> None:
        for _, _, building in state.world.buildings.occupied():
            if not isinstance(building, FuelGenerator) or not building.operational:
                continue
            if building.fuel_left > 0 or building.network is None:
                continue
            if building.network.has_storage and state.stock.take({building.spec.fuel: 1}):
                building.fuel_left = building.spec.burn_time
