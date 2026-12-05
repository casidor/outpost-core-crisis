"""Network system: rebuilds energy networks on demand and balances power."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.game.network.graph import (
    Network,
    NetworkCell,
    Point,
    find_networks,
    nearest_supplier,
)
from src.game.systems.base import System
from src.world.buildings import Building

if TYPE_CHECKING:
    from src.game.state import GameState
    from src.world.world import World


class NetworkSystem(System):
    """Keeps the networks up to date and balances power every tick.

    Networks are rebuilt only after the building layer changes; revision grows
    whenever the networks or their power numbers change, so the UI can refresh.
    """

    def __init__(self, world: World) -> None:
        self.world = world
        self._networks: list[Network] = []
        self._network_of: dict[Building, Network] = {}
        self._dirty = True
        self.revision = 0
        world.buildings.subscribe(self._on_buildings_changed)

    def _on_buildings_changed(self, x: int, y: int, value: Building | None) -> None:
        self._dirty = True

    def refresh(self) -> None:
        """Rebuild networks if buildings changed since the last call."""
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
    def networks(self) -> list[Network]:
        self.refresh()
        return self._networks

    def get(self, x: int, y: int) -> NetworkCell:
        """Network and supplier node that would power a building placed at (x, y)."""
        self.refresh()
        supplier = nearest_supplier(Point(x, y), list(self._network_of))
        if supplier is None:
            return NetworkCell(None, None)
        return NetworkCell(self._network_of[supplier], supplier)

    def update(self, state: GameState, delta_time: float) -> None:
        self.refresh()
        changed = False
        for network in self._networks:
            before = (network.produced, network.consumed)
            network.balance()
            changed = changed or before != (network.produced, network.consumed)
        if changed:
            self.revision += 1
