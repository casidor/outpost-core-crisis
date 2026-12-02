import math

from src.balance import Corrosion
from src.game.corrosion.pathing import passable
from src.game.state import MAX_THREAT

SPAWN_ATTEMPTS = 200


class CoreSpawner:
    def __init__(self, world, rng, spawn_core):
        self.world = world
        self._rng = rng
        self._spawn_core = spawn_core

    def update(self, state, delta_time):
        if state.threat < MAX_THREAT:
            return
        if len(self.world.corrosion.cores) >= self.world.config.max_cores:
            return
        cell = self._spawn_cell()
        if cell is None:
            return
        self._spawn_core(*cell, self._power())
        state.threat = 0.0
        corrosion = self.world.corrosion
        event = "corrosion_returned" if corrosion.started else "corrosion_started"
        corrosion.started = True
        state.emit(event, *cell)

    def _power(self) -> float:
        power = self.world.heat.total / Corrosion.POWER_HEAT
        return max(Corrosion.MIN_POWER, min(Corrosion.MAX_POWER, power))

    def _spawn_cell(self):
        center = self._command_center()
        if center is None:
            return None
        world = self.world
        for _ in range(SPAWN_ATTEMPTS):
            x = self._rng.randrange(world.cols)
            y = self._rng.randrange(world.rows)
            if math.dist((x, y), (center.x, center.y)) < Corrosion.SPAWN_DISTANCE:
                continue
            if passable(world, x, y) and world.buildings[x, y] is None:
                return x, y
        return None

    def _command_center(self):
        for _, _, building in self.world.buildings:
            if building.is_storage:
                return building
        return None
