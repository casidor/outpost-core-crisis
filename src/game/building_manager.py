from src.game.commands import OK, CommandManager, Result
from src.world.buildings import BUILDING_TYPES, BuildingSpec
from src.world.terrain import is_buildable

REFUND_RATE = 0.5


def refund(spec: BuildingSpec) -> dict[str, int]:
    return {
        resource: int(amount * REFUND_RATE) for resource, amount in spec.cost.items()
    }


class BuildingManager(CommandManager):
    def can_build(self, kind: str, x: int, y: int) -> Result:
        spec = BUILDING_TYPES.get(kind)
        if spec is None:
            return False, "Невідома споруда"
        ok, reason = self._check_cell(x, y)
        if not ok:
            return False, reason
        world = self.state.world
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
            if self.state.resources.get(resource, 0) < amount:
                return False, "Не вистачає ресурсів"
        return OK

    def build(self, kind: str, x: int, y: int) -> Result:
        ok, reason = self.can_build(kind, x, y)
        if not ok:
            return False, reason
        spec = BUILDING_TYPES[kind]
        for resource, amount in spec.cost.items():
            self.state.resources[resource] -= amount
        self.state.world.buildings.set(x, y, spec.create(x, y))
        return OK

    def can_demolish(self, x: int, y: int) -> Result:
        building, reason = self._building_at(x, y)
        if building is None:
            return False, reason
        if not building.removable:
            return False, "Цю споруду не можна знести"
        return OK

    def demolish(self, x: int, y: int) -> Result:
        ok, reason = self.can_demolish(x, y)
        if not ok:
            return False, reason
        state = self.state
        building = state.world.buildings.get(x, y)
        for resource, amount in refund(building.spec).items():
            state.resources[resource] = state.resources.get(resource, 0) + amount
        state.world.buildings.set(x, y, None)
        return OK

    def destroy(self, x: int, y: int) -> None:
        buildings = self.state.world.buildings
        if buildings.get(x, y) is not None:
            buildings.set(x, y, None)

    def can_toggle(self, x: int, y: int) -> Result:
        building, reason = self._building_at(x, y)
        if building is None:
            return False, reason
        if not building.switchable:
            return False, "Цю споруду не можна вимкнути"
        return OK

    def toggle(self, x: int, y: int) -> Result:
        ok, reason = self.can_toggle(x, y)
        if not ok:
            return False, reason
        buildings = self.state.world.buildings
        building = buildings.get(x, y)
        building.enabled = not building.enabled
        buildings.notify(x, y)
        return OK
