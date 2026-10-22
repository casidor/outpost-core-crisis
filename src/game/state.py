START_TIME = 60.0
RESOURCE_NAMES = {"iron": "Залізо", "crystal": "Кристал"}
START_RESOURCES = {"iron": 10, "crystal": 0}


class GameState:
    def __init__(self, world):
        self.world = world
        self.resources = dict.fromkeys(RESOURCE_NAMES, 0)
        self.resources = dict(START_RESOURCES)
        self.time_left = START_TIME
        self.status = "playing"

    @property
    def playing(self):
        return self.status == "playing"