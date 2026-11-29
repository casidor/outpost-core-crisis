import math
from typing import TypeVar

from src.world.buildings.base import Building
from src.world.buildings.specs import BuildingSpec, ChargeableSpec, DrillSpec, PulseSpec
from src.world.entity import Chargeable

C = TypeVar("C", bound=ChargeableSpec)


class Node(Building[BuildingSpec]):
    is_node = True


class CommandCenter(Node):
    is_storage = True
    removable = False
    switchable = False

    def on_destroyed(self, state):
        state.status = "lost"


class Generator(Building[BuildingSpec]):
    pass


class Drill(Building[DrillSpec]):
    def __init__(self, spec: DrillSpec, x: int, y: int) -> None:
        super().__init__(spec, x, y)
        self._timer = 0.0

    @property
    def idle_reason(self) -> str | None:
        if self.network is None:
            return "Немає підключення до мережі"
        if not self.network.has_storage:
            return "Немає зв'язку зі сховищем"
        if self.power <= 0:
            return "Немає енергії"
        return None

    def update(self, state, delta_time):
        if self.idle_reason is not None:
            return
        spec = self.spec
        self._timer += delta_time * self.power
        while self._timer >= spec.interval:
            self._timer -= spec.interval
            deposits = state.world.deposits
            deposit = deposits.get(self.x, self.y)
            if deposit is not None:
                taken = deposits.extract(self.x, self.y, spec.rate)
                kind = deposit.kind
                state.resources[kind] = state.resources.get(kind, 0) + taken


class ChargeableBuilding(Chargeable, Building[C]):
    @property
    def capacity(self) -> float:
        return self.spec.capacity

    @property
    def power_use(self):
        if self.full:
            return 0.0
        return super().power_use

    def update(self, state, delta_time):
        if self.network is None or self.full:
            return
        self.charge += self.spec.power_use * self.power * delta_time


class PulseEmitter(ChargeableBuilding[PulseSpec]):
    fires_pulse = True

    def in_range(self, x, y):
        return math.dist((self.x, self.y), (x, y)) <= self.spec.fire_range


class Megastructure(ChargeableBuilding[ChargeableSpec]):
    def update(self, state, delta_time):
        super().update(state, delta_time)
        if self.full:
            state.status = "won"
