from dataclasses import dataclass

from src.world.layer import Layer


class Building:
    def __init__(self, spec):
        self.spec = spec

    def update(self, state, x, y, delta_time):
        pass


class Drill(Building):
    def __init__(self, spec):
        super().__init__(spec)
        self._timer = 0.0

    def update(self, state, x, y, delta_time):
        spec = self.spec
        self._timer += delta_time
        while self._timer >= spec.interval:
            self._timer -= spec.interval
            deposit = state.world.deposits.get(x, y)
            if deposit is not None:
                taken = deposit.extract(spec.rate)
                kind = deposit.kind
                state.resources[kind] = state.resources.get(kind, 0) + taken

class Megastructure(Building):
    def update(self, state, x, y, delta_time):
        state.status = "won"

@dataclass(frozen=True)
class BuildingSpec:
    name: str
    cost: dict
    color: tuple
    requires_deposit: bool = False

    def create(self):
        return Building(self)

@dataclass(frozen=True)
class DrillSpec(BuildingSpec):
    rate: int = 5
    interval: float = 1.0

    def create(self):
        return Drill(self)

@dataclass(frozen=True)
class MegaSpec(BuildingSpec):
    def create(self):
        return Megastructure(self)

BUILDING_TYPES = {
    "drill_1": DrillSpec(
        name="Бур",
        cost={"iron": 10},
        color=(255, 140, 0),
        requires_deposit=True,
        rate=5,
        interval=1.0,
    ),
        "megastructure": MegaSpec(
        name="Мегаструктура",
        cost={"iron": 40, "crystal": 20},
        color=(180, 60, 220),
    ),
}


class BuildingLayer(Layer):
    pass