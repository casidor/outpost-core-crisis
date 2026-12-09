"""Behavior classes of the building kinds."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, TypeVar

from src.balance import Endgame
from src.world.buildings.base import Building
from src.world.buildings.specs import (
    BuildingSpec,
    ChargeableSpec,
    DrillSpec,
    FuelGeneratorSpec,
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
    """Return why a consumer gets no power, or None if it is supplied."""
    if building.network is None:
        return "Немає підключення до мережі"
    if not building.network.has_storage:
        return "Немає зв'язку зі сховищем"
    if building.power <= 0:
        return "Немає енергії"
    return None


class Node(Building[BuildingSpec]):
    """Network node: links to nodes in link_range and supplies buildings in supply_radius."""

    is_node = True


class CommandCenter(Node):
    """Starting node and the storage; vital, so losing it loses the game."""

    is_storage = True
    removable = False
    switchable = False
    vital = True


class Generator(Building[BuildingSpec]):
    """Produces a constant power_output while operational."""


class FuelGenerator(Building[FuelGeneratorSpec]):
    """Produces power and heat only while it has fuel burning.

    The fuel system takes a unit from the stock whenever fuel_left runs out;
    update() burns it down while the building is operational.
    """

    def __init__(self, spec: FuelGeneratorSpec, x: int, y: int) -> None:
        super().__init__(spec, x, y)
        self.fuel_left = 0.0

    def to_dict(self) -> StateData:
        return {**super().to_dict(), "fuel_left": self.fuel_left}

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self.fuel_left = data["fuel_left"]

    @property
    def burning(self) -> bool:
        return self.operational and self.fuel_left > 0

    @property
    def power_output(self) -> float:
        return self.spec.power_output if self.burning else 0.0

    @property
    def heat(self) -> float:
        return self.spec.heat if self.burning else 0.0

    @property
    def idle_reason(self) -> str | None:
        if self.network is None:
            return "Немає підключення до мережі"
        if not self.network.has_storage:
            return "Немає зв'язку зі сховищем"
        return None if self.burning else "Немає вугілля"

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        self.fuel_left = max(0.0, self.fuel_left - delta_time)
        return {}


class Drill(Building[DrillSpec]):
    """Mines the deposit under it; speed scales with the power it gets."""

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
    """Crafts one batch at a time; the processing system decides when to start()."""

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
        """Begin a new batch; inputs are already taken by the processing system."""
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
    """Heals damaged buildings in its radius that do not stand on corrosion."""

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
    """Building that fills its charge from the network while not full."""

    @property
    def capacity(self) -> float:
        return self.spec.capacity

    def to_dict(self) -> StateData:
        return {**super().to_dict(), "charge": self.charge}

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self.charge = data["charge"]

    @property
    def power_use(self) -> float:
        if self.full:
            return 0.0
        return super().power_use

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        if self.network is not None and not self.full:
            self.charge += self.spec.power_use * self.power * delta_time
        return {}


class PulseEmitter(ChargeableBuilding[PulseSpec]):
    """Fires a corrosion pulse at a cell within fire_range once fully charged."""

    def in_range(self, x: int, y: int) -> bool:
        """Return True if (x, y) is within fire_range."""
        return math.dist((self.x, self.y), (x, y)) <= self.spec.fire_range


class Shield(ChargeableBuilding[ShieldSpec]):
    """Dome that absorbs corrosion with its charge.

    When the charge runs out it breaks, rests for cooldown seconds and rises again
    only after charging fully."""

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
        """Take a corrosion hit; breaks the dome when the charge runs out."""
        if not self.active:
            return
        self.charge -= amount
        if self.charge <= 0:
            self.broken = True
            self.cooldown_left = self.spec.cooldown


class Megastructure(ChargeableBuilding[ChargeableSpec]):
    """Final objective: charges through STAGES stages; the game is won when full.

    While charging it runs far hotter than any other building, so the corrosion
    targets it on its own; a ruin falls back to the start of its current stage.
    """

    @property
    def objective_complete(self) -> bool:
        return self.full

    @property
    def stage_size(self) -> float:
        return self.capacity / Endgame.STAGES

    @property
    def stage(self) -> int:
        """Current charging stage, 1..STAGES."""
        return min(Endgame.STAGES, int(self.charge // self.stage_size) + 1)

    @property
    def heat(self) -> float:
        if not self.operational or self.full:
            return super().heat
        return Endgame.CHARGING_HEAT * self.power

    def reset_to_stage_start(self) -> None:
        """Drop the charge back to where the current stage began."""
        self.charge = (self.stage - 1) * self.stage_size
