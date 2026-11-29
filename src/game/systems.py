from src.game.network import NetworkCell, Point, find_networks, nearest_supplier
from src.game.state import MAX_THREAT

HEAT_THREAT_RATE = 0.01


class System:
    def update(self, state, delta_time):
        raise NotImplementedError


class NetworkSystem(System):
    def __init__(self, world):
        self.world = world
        self._networks = []
        self._network_of = {}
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
        self._network_of = {
            node: network for network in self._networks for node in network.nodes
        }
        self._dirty = False
        self.revision += 1

    @property
    def networks(self):
        self.refresh()
        return self._networks

    def get(self, x, y):
        self.refresh()
        supplier = nearest_supplier(Point(x, y), list(self._network_of))
        if supplier is None:
            return NetworkCell(None, None)
        return NetworkCell(self._network_of[supplier], supplier)

    def update(self, state, delta_time):
        self.refresh()
        changed = False
        for network in self._networks:
            before = (network.produced, network.consumed)
            network.balance()
            changed = changed or before != (network.produced, network.consumed)
        if changed:
            self.revision += 1


class HeatSystem(System):
    def __init__(self, world):
        self.world = world

    def update(self, state, delta_time):
        buildings = [building for _, _, building in self.world.buildings.occupied()]
        self.world.heat.rebuild(buildings)


class BuildingSystem(System):
    def update(self, state, delta_time):
        for _, _, building in state.world.buildings.occupied():
            if building.enabled:
                self._store(state, building.update(state.world, delta_time))

    def _store(self, state, produced: dict[str, int]) -> None:
        for resource, amount in produced.items():
            state.resources[resource] = state.resources.get(resource, 0) + amount


class OutcomeSystem(System):
    def update(self, state, delta_time):
        buildings = [building for _, _, building in state.world.buildings]
        if not any(building.vital for building in buildings):
            state.lose()
        elif any(building.objective_complete for building in buildings):
            state.win()


class ThreatSystem(System):
    def update(self, state, delta_time):
        state.threat_rate = state.world.heat.total * HEAT_THREAT_RATE
        state.threat = min(MAX_THREAT, state.threat + state.threat_rate * delta_time)
