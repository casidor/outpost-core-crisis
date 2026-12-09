"""Simulation systems that run every tick."""

from src.game.systems.base import System
from src.game.systems.buildings import BuildingSystem
from src.game.systems.fuel import FuelSystem
from src.game.systems.heat import HeatSystem
from src.game.systems.outcome import OutcomeSystem
from src.game.systems.processing import ProcessingSystem

__all__ = [
    "BuildingSystem",
    "FuelSystem",
    "HeatSystem",
    "OutcomeSystem",
    "ProcessingSystem",
    "System",
]
