from dataclasses import dataclass

from src.world.layer import Layer


class Building:
    def __init__(self, spec, kind):
        self.spec = spec
        self.kind = kind

    def update(self, state, x, y, delta_time):
        pass


class Drill(Building):
    def __init__(self, spec, kind):
        super().__init__(spec, kind)
        self._timer = 0.0

    def update(self, state, x, y, delta_time):
        spec = self.spec
        self._timer += delta_time
        while self._timer >= spec.interval:
            self._timer -= spec.interval
            deposits = state.world.deposits
            deposit = deposits.get(x, y)
            if deposit is not None:
                taken = deposits.extract(x, y, spec.rate)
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

    def create(self, kind):
        return Building(self, kind)

@dataclass(frozen=True)
class DrillSpec(BuildingSpec):
    rate: int = 5
    interval: float = 1.0

    def create(self,kind):
        return Drill(self, kind)

@dataclass(frozen=True)
class MegaSpec(BuildingSpec):
    def create(self, kind):
        return Megastructure(self, kind)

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
    def __init__(self, cols, rows):
        super().__init__(cols, rows)
        self._buildings = {}

    def _store(self, x, y, value):
        super()._store(x, y, value)
        if value is None:
            self._buildings.pop((x, y), None)
        else:
            self._buildings[(x, y)] = value

    def __len__(self):
        return len(self._buildings)

    def occupied(self):
        for (x, y), building in list(self._buildings.items()):
            yield x, y, building