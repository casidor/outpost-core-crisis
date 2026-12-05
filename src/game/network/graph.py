"""Energy network graph: nodes linked by range, shared power per connected group."""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Iterator
from typing import NamedTuple

from src.world.buildings import Building
from src.world.entity import GridEntity


class Point(NamedTuple):
    """A bare grid position, e.g. a hovered cell that has no building."""

    x: int
    y: int


class NetworkCell(NamedTuple):
    """Which network and which node would supply a given cell."""

    network: Network | None
    supplier: Building | None


def distance(a: Point | GridEntity, b: Point | GridEntity) -> float:
    return math.dist((a.x, a.y), (b.x, b.y))


def linked(a: Building, b: Building) -> bool:
    """Two nodes are linked if either one reaches the other with its link_range."""
    return distance(a, b) <= max(a.spec.link_range, b.spec.link_range)


class Network:
    """One connected group of nodes plus the buildings they supply.

    Power is shared: every member gets the same supply ratio produced / consumed
    (capped at 1), so a shortage slows all consumers of the network evenly.
    """

    def __init__(self, nodes: list[Building]) -> None:
        self.nodes = nodes
        self.members: list[Building] = list(nodes)
        self.links = [
            (a, b)
            for index, a in enumerate(nodes)
            for b in nodes[index + 1 :]
            if linked(a, b)
        ]
        self.connections: list[tuple[Building, Building]] = []
        self.produced = 0.0
        self.consumed = 0.0

    def attach(self, building: Building, supplier: Building) -> None:
        """Add a non-node building powered through supplier."""
        self.members.append(building)
        self.connections.append((supplier, building))

    @property
    def has_storage(self) -> bool:
        """True if the network reaches a storage (the command center)."""
        return any(node.is_storage for node in self.nodes)

    @property
    def supply(self) -> float:
        """Share of demand that is met, 0..1."""
        if self.consumed == 0:
            return 1.0
        return min(1.0, self.produced / self.consumed)

    def balance(self) -> None:
        """Recount production and consumption and give members their power share."""
        self.produced = sum(member.power_output for member in self.members)
        self.consumed = sum(member.power_use for member in self.members)
        for member in self.members:
            member.network = self
            member.power = self.supply

    def __repr__(self) -> str:
        return (
            f"Network({len(self.nodes)} nodes, {len(self.members)} members, "
            f"{self.produced:g}/{self.consumed:g})"
        )


def _components(nodes: list[Building]) -> Iterator[list[Building]]:
    """Breadth-first search: yield groups of nodes connected by links."""
    seen = set()
    for start in nodes:
        if start in seen:
            continue
        seen.add(start)
        queue = deque([start])
        component = []
        while queue:
            node = queue.popleft()
            component.append(node)
            for other in nodes:
                if other not in seen and linked(node, other):
                    seen.add(other)
                    queue.append(other)
        yield component


def nearest_supplier(building: Point | GridEntity, nodes: list[Building]) -> Building | None:
    """Nearest node whose supply_radius covers the position, or None."""
    in_range = [
        node for node in nodes if distance(node, building) <= node.spec.supply_radius
    ]
    return min(in_range, key=lambda node: distance(node, building), default=None)


def find_networks(buildings: list[Building]) -> list[Network]:
    """Group operational nodes into networks and attach every other building.

    Buildings outside every supply radius get network None and power 0.
    """
    nodes = [building for building in buildings if building.is_node and building.operational]
    networks = [Network(component) for component in _components(nodes)]
    network_of = {node: network for network in networks for node in network.nodes}
    for building in buildings:
        if building in network_of:
            continue
        building.network = None
        building.power = 0.0
        if building.is_node:
            continue
        supplier = nearest_supplier(building, nodes)
        if supplier is not None:
            network_of[supplier].attach(building, supplier)
    for network in networks:
        network.balance()
    return networks
