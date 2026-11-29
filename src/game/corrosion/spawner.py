import math

from src.balance import Corrosion
from src.game.corrosion.pathing import passable

SPAWN_ATTEMPTS = 200


class CoreSpawner:
    def __init__(self, world, rng, spawn_core):
        self.world = world
        self._rng = rng
        self._spawn_core = spawn_core

    def update(self, state, delta_time):
        if self.world.corrosion.cores:
            return
        if not state.corrosion_started:
            if state.threat < Corrosion.START_THREAT:
                return
        else:
            state.corrosion_return_timer -= delta_time
            if state.corrosion_return_timer > 0:
                return
        cell = self._spawn_cell()
        if cell is None:
            return
        self._spawn_core(*cell)
        event = "corrosion_returned" if state.corrosion_started else "corrosion_started"
        state.corrosion_started = True
        state.corrosion_return_timer = Corrosion.RETURN_DELAY
        state.emit(event, *cell)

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
