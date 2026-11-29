from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypeVar

from src.world.entity import Damageable, GridEntity

if TYPE_CHECKING:
    from src.world.buildings.specs import BuildingSpec
    from src.world.world import World

S = TypeVar("S", bound="BuildingSpec")


class Building(Damageable, GridEntity, Generic[S]):
    is_node = False
    is_storage = False
    fires_pulse = False
    removable = True
    switchable = True
    vital = False

    def __init__(self, spec: S, x: int, y: int) -> None:
        super().__init__(x=x, y=y, max_hp=spec.max_hp)
        self.spec = spec
        self.enabled = True
        self.network = None
        self.power = 0.0

    @property
    def kind(self) -> str:
        return self.spec.kind

    @property
    def power_output(self):
        return self.spec.power_output if self.enabled else 0.0

    @property
    def power_use(self):
        return self.spec.power_use if self.enabled else 0.0

    @property
    def heat(self):
        if not self.enabled:
            return 0.0
        if self.spec.power_use > 0:
            return self.spec.heat * self.power
        return self.spec.heat

    @property
    def idle_reason(self) -> str | None:
        return None

    @property
    def objective_complete(self) -> bool:
        return False

    def update(self, world: World, delta_time: float) -> dict[str, int]:
        return {}

    def __str__(self):
        return f"{self.spec.name} ({self.x}, {self.y})"

    def __repr__(self):
        return f"{type(self).__name__}({self.kind} at {self.x}, {self.y})"
