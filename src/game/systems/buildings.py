from src.game.systems.base import System


class BuildingSystem(System):
    def update(self, state, delta_time):
        for _, _, building in state.world.buildings.occupied():
            if building.operational:
                state.stock.add(building.update(state.world, delta_time))
