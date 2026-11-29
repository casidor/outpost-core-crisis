from __future__ import annotations

import math
from typing import TYPE_CHECKING, TypeVar

from src.world.buildings.base import Building
from src.world.buildings.specs import BuildingSpec, ChargeableSpec, DrillSpec, PulseSpec
from src.world.entity import Chargeable

if TYPE_CHECKING:
    from src.world.world import World

C = TypeVar("C", bound=ChargeableSpec)


class Node(Building[BuildingSpec]):
    is_node = True


class CommandCenter(Node):
    is_storage = True
    removable = False
    switchable = False
    vital = True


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

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        if self.idle_reason is not None:
            return {}
        spec = self.spec
        produced: dict[str, int] = {}
        self._timer += delta_time * self.power
        while self._timer >= spec.interval:
            self._timer -= spec.interval
            deposit = world.deposits.get(self.x, self.y)
            if deposit is not None:
                taken = world.deposits.extract(self.x, self.y, spec.rate)
                produced[deposit.kind] = produced.get(deposit.kind, 0) + taken
        return produced


class ChargeableBuilding(Chargeable, Building[C]):
    @property
    def capacity(self) -> float:
        return self.spec.capacity

    @property
    def power_use(self):
        if self.full:
            return 0.0
        return super().power_use

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        if self.network is not None and not self.full:
            self.charge += self.spec.power_use * self.power * delta_time
        return {}


class PulseEmitter(ChargeableBuilding[PulseSpec]):
    fires_pulse = True

    def in_range(self, x, y):
        return math.dist((self.x, self.y), (x, y)) <= self.spec.fire_range


class Megastructure(ChargeableBuilding[ChargeableSpec]):
    @property
    def objective_complete(self) -> bool:
        return self.full
