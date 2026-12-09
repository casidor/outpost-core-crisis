"""Static building parameters (specs); one spec per building kind in catalog.py."""

from dataclasses import dataclass, field

from src.world.buildings.base import Building


@dataclass(frozen=True)
class BuildingSpec:
    """Shared parameters of a building kind.

    building_class is the behavior class that create() instantiates; specialised specs
    below only add the fields their building needs.
    """

    kind: str
    cost: dict[str, int]
    color: tuple[int, int, int]
    building_class: type[Building] = Building
    requires_deposit: bool = False
    max_hp: float = 100.0
    heat: float = 0.0
    power_use: float = 0.0
    power_output: float = 0.0
    link_range: float = 0.0
    supply_radius: float = 0.0

    def create(self, x: int, y: int) -> Building:
        """Build a new instance of this kind at (x, y)."""
        return self.building_class(self, x, y)


@dataclass(frozen=True)
class DrillSpec(BuildingSpec):
    """Drill: mines rate units every interval seconds at full power."""

    rate: int = 5
    interval: float = 1.0


@dataclass(frozen=True)
class FuelGeneratorSpec(BuildingSpec):
    """Generator that burns one unit of fuel every burn_time seconds to keep running."""

    fuel: str = "coal"
    burn_time: float = 4.0


@dataclass(frozen=True)
class ProcessorSpec(BuildingSpec):
    """Processor: turns inputs into outputs over duration seconds."""

    inputs: dict[str, int] = field(default_factory=dict)
    outputs: dict[str, int] = field(default_factory=dict)
    duration: float = 1.0


@dataclass(frozen=True)
class ChargeableSpec(BuildingSpec):
    """Building that stores energy up to capacity."""

    capacity: float = 0.0


@dataclass(frozen=True)
class RepairStationSpec(BuildingSpec):
    """Repair station: heals heal_fraction of max HP every interval in radius."""

    radius: int = 4
    interval: float = 2.0
    heal_fraction: float = 0.12


@dataclass(frozen=True)
class ShieldSpec(ChargeableSpec):
    """Dome shield: absorbs corrosion with its charge, then rests for cooldown."""

    radius: int = 4
    cooldown: float = 10.0


@dataclass(frozen=True)
class PulseSpec(ChargeableSpec):
    """Pulse emitter: spends a full charge to weaken corrosion and hit cores."""

    fire_range: float = 12.0
    radius: int = 3
    strength: float = 0.8
    core_damage: float = 150.0
