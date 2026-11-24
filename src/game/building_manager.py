from src.world.buildings import BUILDING_TYPES
from src.world.terrain import is_buildable

REFUND_RATE = 0.5


def refund(spec):
    return {
        resource: int(amount * REFUND_RATE) for resource, amount in spec.cost.items()
    }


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
        if not is_buildable(world.terrain.get(x, y)):
            return False, "Тут не можна будувати"
        if world.buildings.get(x, y) is not None:
            return False, "Клітинка зайнята"
        if world.corrosion.infected(x, y):
            return False, "Клітинка заражена"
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
        self.state.world.buildings.set(x, y, spec.create(kind, x, y))
        return True, ""

    def can_demolish(self, x, y):
        state = self.state
        if not state.playing:
            return False, "Гру завершено"
        world = state.world
        if not world.in_bounds(x, y):
            return False, "Поза полем"
        building = world.buildings.get(x, y)
        if building is None:
            return False, "Тут нічого немає"
        if not building.removable:
            return False, "Цю споруду не можна знести"
        return True, ""

    def demolish(self, x, y):
        ok, reason = self.can_demolish(x, y)
        if not ok:
            return False, reason
        state = self.state
        building = state.world.buildings.get(x, y)
        for resource, amount in refund(building.spec).items():
            state.resources[resource] = state.resources.get(resource, 0) + amount
        state.world.buildings.set(x, y, None)
        return True, ""

    def destroy(self, x, y):
        buildings = self.state.world.buildings
        building = buildings.get(x, y)
        if building is None:
            return
        buildings.set(x, y, None)
        building.on_destroyed(self.state)

    def can_toggle(self, x, y):
        state = self.state
        if not state.playing:
            return False, "Гру завершено"
        world = state.world
        if not world.in_bounds(x, y):
            return False, "Поза полем"
        building = world.buildings.get(x, y)
        if building is None:
            return False, "Тут нічого немає"
        if not building.switchable:
            return False, "Цю споруду не можна вимкнути"
        return True, ""

    def toggle(self, x, y):
        ok, reason = self.can_toggle(x, y)
        if not ok:
            return False, reason
        buildings = self.state.world.buildings
        building = buildings.get(x, y)
        building.enabled = not building.enabled
        buildings.notify(x, y)
        return True, ""