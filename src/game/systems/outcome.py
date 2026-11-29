from src.game.systems.base import System


class OutcomeSystem(System):
    def update(self, state, delta_time):
        buildings = [building for _, _, building in state.world.buildings]
        if not any(building.vital for building in buildings):
            state.lose()
        elif any(building.objective_complete for building in buildings):
            state.win()
