from enum import Enum

from src.world.observable import Observable

MAX_THREAT = 100.0
RESOURCE_NAMES = {"iron": "Залізо", "crystal": "Кристал"}
START_RESOURCES = {"iron": 20, "crystal": 0}


class Status(Enum):
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


class GameState(Observable):
    def __init__(self, world):
        super().__init__()
        self.world = world
        self.resources = dict(START_RESOURCES)
        self.elapsed = 0.0
        self.threat = 0.0
        self.threat_rate = 0.0
        self.corrosion_started = False
        self.corrosion_return_timer = 0.0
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