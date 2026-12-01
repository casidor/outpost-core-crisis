from src.game.systems.base import System

HEAT_REFRESH = 0.5


class HeatSystem(System):
    def __init__(self, world):
        self.world = world
        self._sources: tuple[tuple[int, int, float], ...] | None = None
        self._timer = 0.0

    def update(self, state, delta_time):
        self._timer -= delta_time
        if self._timer > 0:
            return
        self._timer = HEAT_REFRESH
        buildings = [building for _, _, building in self.world.buildings.occupied()]
        sources = tuple((building.x, building.y, building.heat) for building in buildings)
        if sources == self._sources:
            return
        self._sources = sources
        self.world.heat.rebuild(buildings)
