from __future__ import annotations

import math
from typing import TYPE_CHECKING, TypeVar

from src.world.buildings.base import Building
from src.world.buildings.specs import (
    BuildingSpec,
    ChargeableSpec,
    DrillSpec,
    ProcessorSpec,
    PulseSpec,
    RepairStationSpec,
    ShieldSpec,
)
from src.world.entity import Chargeable, StateData

if TYPE_CHECKING:
    from src.world.world import World

C = TypeVar("C", bound=ChargeableSpec)


def supply_reason(building: Building) -> str | None:
    if building.network is None:
        return "Немає підключення до мережі"
    if not building.network.has_storage:
        return "Немає зв'язку зі сховищем"
    if building.power <= 0:
        return "Немає енергії"
    return None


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

    def to_dict(self) -> StateData:
        return {**super().to_dict(), "timer": self._timer}

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self._timer = data["timer"]

    @property
    def idle_reason(self) -> str | None:
        return supply_reason(self)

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


class Processor(Building[ProcessorSpec]):
    def __init__(self, spec: ProcessorSpec, x: int, y: int) -> None:
        super().__init__(spec, x, y)
        self.working = False
        self.progress = 0.0
        self.waiting: str | None = None

    def to_dict(self) -> StateData:
        return {**super().to_dict(), "working": self.working, "progress": self.progress}

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self.working = data["working"]
        self.progress = data["progress"]

    @property
    def idle_reason(self) -> str | None:
        return supply_reason(self)

    @property
    def power_use(self) -> float:
        return super().power_use if self.working else 0.0

    @property
    def heat(self) -> float:
        return super().heat if self.working else 0.0

    def start(self) -> None:
        self.working = True
        self.progress = 0.0
        self.waiting = None

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        if not self.working or self.idle_reason is not None:
            return {}
        self.progress += delta_time * self.power / self.spec.duration
        if self.progress < 1.0:
            return {}
        self.working = False
        self.progress = 0.0
        return dict(self.spec.outputs)


class RepairStation(Building[RepairStationSpec]):
    def __init__(self, spec: RepairStationSpec, x: int, y: int) -> None:
        super().__init__(spec, x, y)
        self._timer = 0.0
        self.patients = 0

    def to_dict(self) -> StateData:
        return {**super().to_dict(), "timer": self._timer}

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self._timer = data["timer"]

    @property
    def power_use(self) -> float:
        return super().power_use if self.patients else 0.0

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        patients = self._patients(world)
        self.patients = len(patients)
        if not patients or self.network is None:
            self._timer = 0.0
            return {}
        spec = self.spec
        self._timer += delta_time * self.power
        while self._timer >= spec.interval:
            self._timer -= spec.interval
            for building in patients:
                building.hp += building.max_hp * spec.heal_fraction
        return {}

    def _patients(self, world: World) -> list[Building]:
        patients = []
        layer = world.buildings
        for x, y, _ in layer.cells_around(self.x, self.y, self.spec.radius):
            building = layer.get(x, y)
            if building is None or building.ruined or building.hp >= building.max_hp:
                continue
            if not world.corrosion.infected(x, y):
                patients.append(building)
        return patients


class ChargeableBuilding(Chargeable, Building[C]):
    @property
    def capacity(self) -> float:
        return self.spec.capacity

    def to_dict(self) -> StateData:
        return {**super().to_dict(), "charge": self.charge}

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self.charge = data["charge"]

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
    def in_range(self, x, y):
        return math.dist((self.x, self.y), (x, y)) <= self.spec.fire_range


class Shield(ChargeableBuilding[ShieldSpec]):
    def __init__(self, spec: ShieldSpec, x: int, y: int) -> None:
        super().__init__(spec, x, y)
        self.broken = True
        self.cooldown_left = 0.0

    def to_dict(self) -> StateData:
        return {
            **super().to_dict(),
            "broken": self.broken,
            "cooldown_left": self.cooldown_left,
        }

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self.broken = data["broken"]
        self.cooldown_left = data["cooldown_left"]

    @property
    def active(self) -> bool:
        return self.operational and not self.broken

    @property
    def power_use(self) -> float:
        if self.cooldown_left > 0:
            return 0.0
        return super().power_use

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        if self.cooldown_left > 0:
            self.cooldown_left = max(0.0, self.cooldown_left - delta_time)
            return {}
        super().update(world, delta_time)
        if self.broken and self.full:
            self.broken = False
        return {}

    def absorb(self, amount: float) -> None:
        if not self.active:
            return
        self.charge -= amount
        if self.charge <= 0:
            self.broken = True
            self.cooldown_left = self.spec.cooldown


class Megastructure(ChargeableBuilding[ChargeableSpec]):
    @property
    def objective_complete(self) -> bool:
        return self.full
