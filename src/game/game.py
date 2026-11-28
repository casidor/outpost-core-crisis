import random

from src.game.building_manager import BuildingManager
from src.game.clock import TICK, Clock
from src.game.corrosion_system import CorrosionSystem
from src.game.save import load_state
from src.game.state import GameState
from src.game.systems import BuildingSystem, HeatSystem, NetworkSystem, ThreatSystem
from src.world.world import build_world


class Game:
    def __init__(self, state):
        self.state = state
        self.clock = Clock()
        self.builder = BuildingManager(state)
        self.network = NetworkSystem(state.world)
        self.systems = [
            self.network,
            BuildingSystem(),
            HeatSystem(state.world),
            CorrosionSystem(state.world, self.builder, random.Random(state.world.seed)),
            ThreatSystem(),
        ]

    @classmethod
    def new(cls):
        return cls(GameState(build_world()))

    @classmethod
    def from_save(cls, path):
        return cls(load_state(path))

    def build(self, kind, x, y):
        return self.builder.build(kind, x, y)

    def demolish(self, x, y):
        return self.builder.demolish(x, y)

    def toggle(self, x, y):
        return self.builder.toggle(x, y)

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
                return
