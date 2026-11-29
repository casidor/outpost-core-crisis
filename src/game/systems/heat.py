from src.game.systems.base import System


class HeatSystem(System):
    def __init__(self, world):
        self.world = world
        self._sources: tuple[tuple[int, int, float], ...] | None = None

    def update(self, state, delta_time):
        buildings = [building for _, _, building in self.world.buildings.occupied()]
        sources = tuple((building.x, building.y, building.heat) for building in buildings)
        if sources == self._sources:
            return
        self._sources = sources
        self.world.heat.rebuild(buildings)
