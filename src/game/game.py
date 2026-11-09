from src.game.save import load_state
from src.game.building_manager import BuildingManager
from src.game.state import MAX_THREAT, GameState
from src.world.world import build_world

BASE_THREAT_RATE = 0.15
BUILDING_THREAT_RATE = 0.05


class Game:
    def __init__(self, state):
        self.state = state
        self.builder = BuildingManager(state)

    @classmethod
    def new(cls):
        return cls(GameState(build_world()))

    @classmethod
    def from_save(cls, path):
        return cls(load_state(path))

    def build(self, kind, x, y):
        return self.builder.build(kind, x, y)

    def update(self, delta_time):
        state = self.state
        if not state.playing:
            return
        state.elapsed += delta_time
        buildings = 0
        for x, y, building in state.world.buildings.occupied():
            building.update(state, x, y, delta_time)
            buildings += 1
        if not state.playing:
            return
        rate = BASE_THREAT_RATE + buildings * BUILDING_THREAT_RATE
        state.threat += rate * delta_time
        if state.threat >= MAX_THREAT:
            state.threat = MAX_THREAT
            state.status = "lost"