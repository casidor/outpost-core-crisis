"""Building commands: build, demolish, restore and switch on/off."""

from src.game.commands import OK, CommandManager, Result
from src.world.buildings import BUILDING_TYPES, BuildingSpec
from src.world.terrain import is_buildable

REFUND_RATE = 0.5
RESTORE_RATE = 0.5


def _share(spec: BuildingSpec, rate: float) -> dict[str, int]:
    return {resource: int(amount * rate) for resource, amount in spec.cost.items()}


def refund(spec: BuildingSpec) -> dict[str, int]:
    """Resources returned when a working building is demolished."""
    return _share(spec, REFUND_RATE)


def restore_cost(spec: BuildingSpec) -> dict[str, int]:
    """Price of restoring a ruin."""
    return _share(spec, RESTORE_RATE)


class BuildingManager(CommandManager):
    """Player commands on buildings: build, demolish, restore and toggle.

    Every command has a can_* check returning (ok, reason) for the UI.
    """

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
        if not self.state.stock.has(spec.cost):
            return False, "Не вистачає ресурсів"
        return OK

    def build(self, kind: str, x: int, y: int) -> Result:
        ok, reason = self.can_build(kind, x, y)
        if not ok:
            return False, reason
        spec = BUILDING_TYPES[kind]
        self.state.stock.take(spec.cost)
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
        assert building is not None
        if not building.ruined:
            state.stock.add(refund(building.spec))
        state.world.buildings.set(x, y, None)
        return OK

    def can_restore(self, x: int, y: int) -> Result:
        building, reason = self._building_at(x, y)
        if building is None:
            return False, reason
        if not building.ruined:
            return False, "Споруда не зруйнована"
        if self.state.world.corrosion.infected(x, y):
            return False, "Спершу очистіть клітинку від корозії"
        if not self.state.stock.has(restore_cost(building.spec)):
            return False, "Не вистачає ресурсів"
        return OK

    def restore(self, x: int, y: int) -> Result:
        ok, reason = self.can_restore(x, y)
        if not ok:
            return False, reason
        buildings = self.state.world.buildings
        building = buildings.get(x, y)
        assert building is not None
        self.state.stock.take(restore_cost(building.spec))
        building.hp = building.max_hp
        buildings.notify(x, y)
        return OK

    def can_toggle(self, x: int, y: int) -> Result:
        building, reason = self._building_at(x, y)
        if building is None:
            return False, reason
        if not building.switchable:
            return False, "Цю споруду не можна вимкнути"
        if building.ruined:
            return False, "Споруда зруйнована"
        return OK

    def toggle(self, x: int, y: int) -> Result:
        ok, reason = self.can_toggle(x, y)
        if not ok:
            return False, reason
        buildings = self.state.world.buildings
        building = buildings.get(x, y)
        assert building is not None
        building.enabled = not building.enabled
        buildings.notify(x, y)
        return OK
