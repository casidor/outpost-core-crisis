from src.game.network import find_networks
from src.game.state import MAX_THREAT

BASE_THREAT_RATE = 0.15
BUILDING_THREAT_RATE = 0.05


class System:
    def update(self, state, delta_time):
        raise NotImplementedError


class NetworkSystem(System):
    def __init__(self, world):
        self.world = world
        self._networks = []
        self._dirty = True
        self.revision = 0
        world.buildings.subscribe(self._on_buildings_changed)

    def _on_buildings_changed(self, x, y, value):
        self._dirty = True

    def refresh(self):
        if not self._dirty:
            return
        buildings = [building for _, _, building in self.world.buildings.occupied()]
        self._networks = find_networks(buildings)
        self._dirty = False
        self.revision += 1

    @property
    def networks(self):
        self.refresh()
        return self._networks

    def update(self, state, delta_time):
        self.refresh()


class BuildingSystem(System):
    def update(self, state, delta_time):
        for _, _, building in state.world.buildings.occupied():
            building.update(state, delta_time)


class ThreatSystem(System):
    def update(self, state, delta_time):
        rate = BASE_THREAT_RATE + len(state.world.buildings) * BUILDING_THREAT_RATE
        state.threat += rate * delta_time
        if state.threat >= MAX_THREAT:
            state.threat = MAX_THREAT
            state.status = "lost"
