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
    HeatSystem,
    OutcomeSystem,
    ProcessingSystem,
)
from src.game.telemetry import Telemetry
from src.world.config import WorldConfig
from src.world.world import build_world


class Game:
    def __init__(self, state, telemetry: bool = False):
        self.state = state
        self.clock = Clock()
        self.builder = BuildingManager(state)
        self.network = NetworkSystem(state.world)
        self.corrosion = CorrosionSystem(state.world, random.Random(state.world.seed))
        self.defense = DefenseManager(state, self.corrosion)
        self.systems = [
            self.network,
            ProcessingSystem(),
            BuildingSystem(),
            HeatSystem(state.world),
            Director(state, self.corrosion),
            self.corrosion,
            OutcomeSystem(),
        ]
        self.telemetry = Telemetry(self.network) if telemetry else None

    @classmethod
    def new(
        cls,
        telemetry: bool = False,
        config: WorldConfig | None = None,
        seed: int | None = None,
    ):
        return cls(GameState(build_world(seed=seed, config=config)), telemetry)

    @classmethod
    def from_save(cls, path: str) -> "Game":
        return cls(load_game(path))

    def update(self, delta_time):
        for _ in range(self.clock.advance(delta_time)):
            if not self.state.playing:
                return
            self._tick()

    def _tick(self):
        state = self.state
        state.elapsed += TICK
        for system in self.systems:
            system.update(state, TICK)
            if not state.playing:
                break
        if self.telemetry is not None:
            self.telemetry.update(state, TICK)
