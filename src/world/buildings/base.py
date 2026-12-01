from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypeVar

from src.world.entity import Damageable, GridEntity, StateData

if TYPE_CHECKING:
    from src.world.buildings.specs import BuildingSpec
    from src.world.world import World

S = TypeVar("S", bound="BuildingSpec")


class Building(Damageable, GridEntity, Generic[S]):
    is_node = False
    is_storage = False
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

    def to_dict(self) -> StateData:
        return {
            "kind": self.kind,
            "x": self.x,
            "y": self.y,
            "enabled": self.enabled,
            **super().to_dict(),
        }

    def restore(self, data: StateData) -> None:
        super().restore(data)
        self.enabled = data["enabled"]

    @property
    def ruined(self) -> bool:
        return self.destroyed

    @property
    def operational(self) -> bool:
        return self.enabled and not self.ruined

    @property
    def power_output(self) -> float:
        return self.spec.power_output if self.operational else 0.0

    @property
    def power_use(self) -> float:
        return self.spec.power_use if self.operational else 0.0

    @property
    def heat(self) -> float:
        if not self.operational:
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
        return f"{self.spec.kind} ({self.x}, {self.y})"

    def __repr__(self):
        return f"{type(self).__name__}({self.kind} at {self.x}, {self.y})"
