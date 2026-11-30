from dataclasses import dataclass, field

from src.world.buildings.base import Building


@dataclass(frozen=True)
class BuildingSpec:
    kind: str
    cost: dict
    color: tuple
    building_class: type[Building] = Building
    requires_deposit: bool = False
    max_hp: float = 100.0
    heat: float = 0.0
    power_use: float = 0.0
    power_output: float = 0.0
    link_range: float = 0.0
    supply_radius: float = 0.0

    def create(self, x: int, y: int) -> Building:
        return self.building_class(self, x, y)


@dataclass(frozen=True)
class DrillSpec(BuildingSpec):
    rate: int = 5
    interval: float = 1.0


@dataclass(frozen=True)
class ProcessorSpec(BuildingSpec):
    inputs: dict[str, int] = field(default_factory=dict)
    outputs: dict[str, int] = field(default_factory=dict)
    duration: float = 1.0


@dataclass(frozen=True)
class ChargeableSpec(BuildingSpec):
    capacity: float = 0.0


@dataclass(frozen=True)
class RepairStationSpec(BuildingSpec):
    radius: int = 4
    interval: float = 2.0
    heal_fraction: float = 0.12


@dataclass(frozen=True)
class ShieldSpec(ChargeableSpec):
    radius: int = 4
    cooldown: float = 10.0


@dataclass(frozen=True)
class PulseSpec(ChargeableSpec):
    fire_range: float = 12.0
    radius: int = 3
    strength: float = 0.8
    core_damage: float = 150.0
