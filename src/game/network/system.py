from src.game.network.graph import NetworkCell, Point, find_networks, nearest_supplier
from src.game.systems.base import System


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
