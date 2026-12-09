"""Game: wires state, systems and player commands together."""

import random

from src.game.building_manager import BuildingManager
from src.game.clock import TICK, Clock
from src.game.corrosion import CorrosionSystem
from src.game.defense_manager import DefenseManager
from src.game.director.director import Director
from src.game.network import NetworkSystem
from src.game.save import load_game
from src.game.state import GameState
from src.game.systems import (
    BuildingSystem,
    FuelSystem,
    HeatSystem,
    OutcomeSystem,
    ProcessingSystem,
)
from src.game.systems.base import System
from src.game.telemetry import Telemetry
from src.world.config import WorldConfig
from src.world.world import build_world


class Game:
    """The conductor of a match: owns the state, the clock, systems and managers.

    Systems run in a fixed order every tick: network, processing, buildings, heat,
    director, corrosion, outcome.
    """

    def __init__(self, state: GameState, telemetry: bool = False) -> None:
        self.state = state
        self.clock = Clock()
        self.builder = BuildingManager(state)
        self.network = NetworkSystem(state.world)
        self.corrosion = CorrosionSystem(state.world, random.Random(state.world.seed))
        self.defense = DefenseManager(state, self.corrosion)
        self.systems: list[System] = [
            self.network,
            FuelSystem(),
            ProcessingSystem(),
            BuildingSystem(),
            HeatSystem(state.world),
            Director(state, self.corrosion),
            self.corrosion,
            OutcomeSystem(),
        ]
        self.telemetry = Telemetry(state, self.network) if telemetry else None

    @classmethod
    def new(
        cls,
        telemetry: bool = False,
        config: WorldConfig | None = None,
        seed: int | None = None,
    ) -> "Game":
        """Start a match on a newly generated world."""
        return cls(GameState(build_world(seed=seed, config=config)), telemetry)

    @classmethod
    def from_save(cls, path: str, telemetry: bool = False) -> "Game":
        """Continue a match from a save file."""
        return cls(load_game(path), telemetry)

    def update(self, delta_time: float) -> None:
        """Run as many ticks as the clock gives for this frame."""
        for _ in range(self.clock.advance(delta_time)):
            if not self.state.playing:
                return
            self._tick()

    def _tick(self) -> None:
        state = self.state
        state.elapsed += TICK
        for system in self.systems:
            system.update(state, TICK)
            if not state.playing:
                break
        if self.telemetry is not None:
            self.telemetry.update(state, TICK)
