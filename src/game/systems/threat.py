from src.balance import Corrosion
from src.game.state import MAX_THREAT
from src.game.systems.base import System

class ThreatSystem(System):
    def update(self, state, delta_time):
        world = state.world
        state.threat_rate = world.heat.total * Corrosion.THREAT_RATE * world.config.threat
        state.threat = min(MAX_THREAT, state.threat + state.threat_rate * delta_time)
