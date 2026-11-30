from enum import Enum

from src.game.production import ProductionStats
from src.game.stock import Stock
from src.world.observable import Observable

MAX_THREAT = 100.0
START_RESOURCES = {"iron": 20, "crystal": 0}
DEFAULT_TARGETS = {"steel": 50, "wire": 50, "electronics": 50, "quantum_core": 2}


class Status(Enum):
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


class GameState(Observable):
    def __init__(self, world):
        super().__init__()
        self.world = world
        self.stock = Stock(START_RESOURCES)
        self.targets = dict(DEFAULT_TARGETS)
        self.production = ProductionStats()
        self.elapsed = 0.0
        self.threat = 0.0
        self.threat_rate = 0.0
        self.status = Status.PLAYING

    @property
    def playing(self) -> bool:
        return self.status is Status.PLAYING

    def win(self) -> None:
        if self.playing:
            self.status = Status.WON

    def lose(self) -> None:
        if self.playing:
            self.status = Status.LOST