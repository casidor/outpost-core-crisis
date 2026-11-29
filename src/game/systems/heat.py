from src.game.systems.base import System


class HeatSystem(System):
    def __init__(self, world):
        self.world = world

    def update(self, state, delta_time):
        buildings = [building for _, _, building in self.world.buildings.occupied()]
        self.world.heat.rebuild(buildings)
