from src.game.systems.base import System


class BuildingSystem(System):
    def update(self, state, delta_time):
        for _, _, building in state.world.buildings.occupied():
            if building.operational:
                self._store(state, building.update(state.world, delta_time))

    def _store(self, state, produced: dict[str, int]) -> None:
        for resource, amount in produced.items():
            state.resources[resource] = state.resources.get(resource, 0) + amount
