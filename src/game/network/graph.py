import math
from collections import deque
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


class NetworkCell(NamedTuple):
    network: object
    supplier: object


def distance(a, b):
    return math.dist((a.x, a.y), (b.x, b.y))


def linked(a, b):
    return distance(a, b) <= max(a.spec.link_range, b.spec.link_range)


class Network:
    def __init__(self, nodes):
        self.nodes = nodes
        self.members = list(nodes)
        self.links = [
            (a, b)
            for index, a in enumerate(nodes)
            for b in nodes[index + 1 :]
            if linked(a, b)
        ]
        self.connections = []
        self.produced = 0.0
        self.consumed = 0.0

    def attach(self, building, supplier):
        self.members.append(building)
        self.connections.append((supplier, building))

    @property
    def has_storage(self):
        return any(node.is_storage for node in self.nodes)

    @property
    def supply(self):
        if self.consumed == 0:
            return 1.0
        return min(1.0, self.produced / self.consumed)

    def balance(self):
        self.produced = sum(member.power_output for member in self.members)
        self.consumed = sum(member.power_use for member in self.members)
        for member in self.members:
            member.network = self
            member.power = self.supply

    def __repr__(self):
        return (
            f"Network({len(self.nodes)} nodes, {len(self.members)} members, "
            f"{self.produced:g}/{self.consumed:g})"
        )


def _components(nodes):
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


def nearest_supplier(building, nodes):
    in_range = [
        node for node in nodes if distance(node, building) <= node.spec.supply_radius
    ]
    return min(in_range, key=lambda node: distance(node, building), default=None)


def find_networks(buildings):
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
