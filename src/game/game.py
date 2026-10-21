from src.game.state import GameState
from src.world.world import build_world


class Game:
    def __init__(self):
        self.state = GameState(build_world())

    def update(self, delta_time):
        state = self.state
        if not state.playing:
            return
        state.time_left -= delta_time
        if state.time_left <= 0:
            state.time_left = 0
            state.status = "lost"