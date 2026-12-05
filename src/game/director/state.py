"""Saved state of the virus director."""

from dataclasses import dataclass, field
from enum import Enum

from src.world.entity import StateData


class DirectorPhase(Enum):
    """Buildup fills the threat meter, warning counts down to a new core, calm rests."""

    BUILDUP = "buildup"
    WARNING = "warning"
    CALM = "calm"


@dataclass
class DirectorState:
    """Saved director memory; pressure is recomputed every tick and not saved."""

    phase: DirectorPhase = DirectorPhase.BUILDUP
    timer: float = 0.0
    pending: tuple[int, int] | None = None
    pending_power: float = 1.0
    ruins: list[float] = field(default_factory=list)
    pressure: float = 0.0

    def to_dict(self) -> StateData:
        return {
            "phase": self.phase.value,
            "timer": self.timer,
            "pending": None if self.pending is None else list(self.pending),
            "pending_power": self.pending_power,
            "ruins": list(self.ruins),
        }

    @classmethod
    def from_dict(cls, data: StateData) -> "DirectorState":
        pending = data.get("pending")
        return cls(
            phase=DirectorPhase(data.get("phase", DirectorPhase.BUILDUP.value)),
            timer=data.get("timer", 0.0),
            pending=None if pending is None else (pending[0], pending[1]),
            pending_power=data.get("pending_power", 1.0),
            ruins=list(data.get("ruins", [])),
        )
