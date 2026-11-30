from src.game.state import MAX_THREAT
from src.game.systems.base import System

HEAT_THREAT_RATE = 0.005


class ThreatSystem(System):
    def update(self, state, delta_time):
        state.threat_rate = state.world.heat.total * HEAT_THREAT_RATE
        state.threat = min(MAX_THREAT, state.threat + state.threat_rate * delta_time)
