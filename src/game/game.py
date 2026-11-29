import random

from src.game.building_manager import BuildingManager
from src.game.clock import TICK, Clock
from src.game.corrosion import CorrosionSystem
from src.game.save import load_state
from src.game.state import GameState
from src.game.systems import (
    BuildingSystem,
    HeatSystem,
    NetworkSystem,
    OutcomeSystem,
    ThreatSystem,
)
from src.world.world import build_world


class Game:
    def __init__(self, state):
        self.state = state
        self.clock = Clock()
        self.builder = BuildingManager(state)
        self.network = NetworkSystem(state.world)
        self.corrosion = CorrosionSystem(
            state.world, self.builder, random.Random(state.world.seed)
        )
        self.systems = [
            self.network,
            BuildingSystem(),
            HeatSystem(state.world),
            self.corrosion,
            ThreatSystem(),
            OutcomeSystem(),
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

    def check_pulse(self, emitter_cell: tuple[int, int]) -> tuple[bool, str]:
        if not self.state.playing:
            return False, "Гру завершено"
        emitter = self.state.world.buildings.get(*emitter_cell)
        if emitter is None or not emitter.fires_pulse:
            return False, "Установку втрачено"
        if not emitter.enabled:
            return False, "Установку вимкнено"
        if not emitter.full:
            return False, "Ще заряджається"
        return True, ""

    def fire_pulse(
        self, emitter_cell: tuple[int, int], target_cell: tuple[int, int]
    ) -> tuple[bool, str]:
        ok, reason = self.check_pulse(emitter_cell)
        if not ok:
            return False, reason
        emitter = self.state.world.buildings.get(*emitter_cell)
        if not emitter.in_range(*target_cell):
            return False, "Поза радіусом дії"
        spec = emitter.spec
        emitter.spend()
        self.corrosion.apply_pulse(*target_cell, spec.radius, spec.strength, spec.core_damage)
        self.state.emit("pulse_fired", *target_cell, spec.radius)
        return True, ""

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
