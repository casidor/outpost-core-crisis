"""Game state: the single data object of a match."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from src.game.director.state import DirectorState
from src.game.production import ProductionStats
from src.game.stock import Stock
from src.world.observable import Observable

if TYPE_CHECKING:
    from src.world.world import World

MAX_THREAT = 100.0
START_RESOURCES = {"iron": 20}
DEFAULT_TARGETS = {"steel": 50, "wire": 50, "electronics": 50, "quantum_core": 2}
MAX_TARGET = 200


class Status(Enum):
    """Whether the match is still going."""

    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


class GameState(Observable):
    """All data of one match; systems change it, the UI only reads it.

    Also the event bus: systems emit named events (e.g. "core_incoming") and the
    UI and the director subscribe to them.
    """

    def __init__(self, world: World) -> None:
        super().__init__()
        self.world = world
        self.stock = Stock(START_RESOURCES)
        self.targets: dict[str, int] = dict(DEFAULT_TARGETS)
        self.production = ProductionStats()
        self.elapsed = 0.0
        self.threat = 0.0
        self.threat_rate = 0.0
        self.director = DirectorState()
        self.status = Status.PLAYING

    def set_target(self, kind: str, amount: int) -> None:
        """Set a production target, clamped to 0..MAX_TARGET."""
        self.targets[kind] = max(0, min(MAX_TARGET, int(amount)))

    @property
    def playing(self) -> bool:
        return self.status is Status.PLAYING

    def win(self) -> None:
        if self.playing:
            self.status = Status.WON

    def lose(self) -> None:
        if self.playing:
            self.status = Status.LOST