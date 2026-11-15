from src.game.state import MAX_THREAT

BASE_THREAT_RATE = 0.15
BUILDING_THREAT_RATE = 0.05


class System:
    def update(self, state, delta_time):
        raise NotImplementedError


class BuildingSystem(System):
    def update(self, state, delta_time):
        for x, y, building in state.world.buildings.occupied():
            building.update(state, x, y, delta_time)


class ThreatSystem(System):
    def update(self, state, delta_time):
        rate = BASE_THREAT_RATE + len(state.world.buildings) * BUILDING_THREAT_RATE
        state.threat += rate * delta_time
        if state.threat >= MAX_THREAT:
            state.threat = MAX_THREAT
            state.status = "lost"
