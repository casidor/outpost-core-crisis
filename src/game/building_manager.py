from src.world.buildings import BUILDING_TYPES
from src.world.terrain import is_buildable


class BuildingManager:
    def __init__(self, state):
        self.state = state

    def can_build(self, kind, x, y):
        state = self.state
        spec = BUILDING_TYPES.get(kind)
        if spec is None:
            return False, "Невідома споруда"
        if not state.playing:
            return False, "Гру завершено"
        world = state.world
        if not world.in_bounds(x, y):
            return False, "Поза полем"
        if not world.in_bounds(x, y):
            return False, "Поза полем"
        if not is_buildable(world.terrain.get(x, y)):
            return False, "Тут не можна будувати"
        if world.buildings.get(x, y) is not None:
            return False, "Клітинка зайнята"
        if spec.requires_deposit:
            deposit = world.deposits.get(x, y)
            if deposit is None or deposit.depleted:
                return False, "Потрібне родовище"
        for resource, amount in spec.cost.items():
            if state.resources.get(resource, 0) < amount:
                return False, "Не вистачає ресурсів"
        return True, ""

    def build(self, kind, x, y):
        ok, reason = self.can_build(kind, x, y)
        if not ok:
            return False, reason
        spec = BUILDING_TYPES[kind]
        for resource, amount in spec.cost.items():
            self.state.resources[resource] -= amount
        self.state.world.buildings.set(x, y, spec.create(kind))
        return True, ""