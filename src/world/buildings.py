import math
from dataclasses import dataclass

from src.world.entity import Chargeable, Damageable, GridEntity
from src.world.layer import Layer


class Building(Damageable, GridEntity):
    is_node = False
    is_storage = False
    fires_pulse = False
    removable = True
    switchable = True

    def __init__(self, spec, kind, x, y):
        super().__init__(x=x, y=y, max_hp=spec.max_hp)
        self.spec = spec
        self.kind = kind
        self.enabled = True
        self.network = None
        self.power = 0.0

    @property
    def power_output(self):
        return self.spec.power_output if self.enabled else 0.0

    @property
    def power_use(self):
        return self.spec.power_use if self.enabled else 0.0

    @property
    def heat(self):
        if not self.enabled:
            return 0.0
        if self.spec.power_use > 0:
            return self.spec.heat * self.power
        return self.spec.heat

    def update(self, state, delta_time):
        pass

    def on_destroyed(self, state):
        pass

    def __str__(self):
        return f"{self.spec.name} ({self.x}, {self.y})"

    def __repr__(self):
        return f"{type(self).__name__}({self.kind} at {self.x}, {self.y})"


class Node(Building):
    is_node = True


class CommandCenter(Node):
    is_storage = True
    removable = False
    switchable = False

    def on_destroyed(self, state):
        state.status = "lost"


class Generator(Building):
    pass


class Drill(Building):
    def __init__(self, spec, kind, x, y):
        super().__init__(spec, kind, x, y)
        self._timer = 0.0

    @property
    def idle_reason(self):
        if self.network is None:
            return "Немає підключення до мережі"
        if not self.network.has_storage:
            return "Немає зв'язку зі сховищем"
        if self.power <= 0:
            return "Немає енергії"
        return None

    def update(self, state, delta_time):
        if self.idle_reason is not None:
            return
        spec = self.spec
        self._timer += delta_time * self.power
        while self._timer >= spec.interval:
            self._timer -= spec.interval
            deposits = state.world.deposits
            deposit = deposits.get(self.x, self.y)
            if deposit is not None:
                taken = deposits.extract(self.x, self.y, spec.rate)
                kind = deposit.kind
                state.resources[kind] = state.resources.get(kind, 0) + taken


class ChargeableBuilding(Chargeable, Building):
    @property
    def capacity(self):
        return self.spec.capacity

    @property
    def power_use(self):
        if self.full:
            return 0.0
        return super().power_use

    def update(self, state, delta_time):
        if self.network is None or self.full:
            return
        self.charge += self.spec.power_use * self.power * delta_time


class PulseEmitter(ChargeableBuilding):
    fires_pulse = True

    def in_range(self, x, y):
        return math.dist((self.x, self.y), (x, y)) <= self.spec.fire_range


class Megastructure(ChargeableBuilding):
    def update(self, state, delta_time):
        super().update(state, delta_time)
        if self.full:
            state.status = "won"


@dataclass(frozen=True)
class BuildingSpec:
    name: str
    cost: dict
    color: tuple
    requires_deposit: bool = False
    max_hp: float = 100.0
    heat: float = 0.0
    power_use: float = 0.0
    power_output: float = 0.0
    link_range: float = 0.0
    supply_radius: float = 0.0
    description: str = ""

    def create(self, kind, x, y):
        return Building(self, kind, x, y)


@dataclass(frozen=True)
class DrillSpec(BuildingSpec):
    rate: int = 5
    interval: float = 1.0

    def create(self, kind, x, y):
        return Drill(self, kind, x, y)


@dataclass(frozen=True)
class NodeSpec(BuildingSpec):
    link_range: float = 8.0
    supply_radius: float = 4.0

    def create(self, kind, x, y):
        return Node(self, kind, x, y)


@dataclass(frozen=True)
class CommandCenterSpec(NodeSpec):
    def create(self, kind, x, y):
        return CommandCenter(self, kind, x, y)


@dataclass(frozen=True)
class GeneratorSpec(BuildingSpec):
    def create(self, kind, x, y):
        return Generator(self, kind, x, y)


@dataclass(frozen=True)
class ChargeableSpec(BuildingSpec):
    capacity: float = 0.0


@dataclass(frozen=True)
class PulseSpec(ChargeableSpec):
    fire_range: float = 12.0
    radius: int = 3
    strength: float = 0.8
    core_damage: float = 150.0

    def create(self, kind, x, y):
        return PulseEmitter(self, kind, x, y)


@dataclass(frozen=True)
class MegaSpec(ChargeableSpec):
    def create(self, kind, x, y):
        return Megastructure(self, kind, x, y)


BUILDING_TYPES = {
    "command_center": CommandCenterSpec(
        name="Командний центр",
        cost={},
        color=(70, 130, 220),
        power_output=5.0,
        max_hp=300.0,
        heat=2.0,
        link_range=8.0,
        supply_radius=5.0,
        description="Серце аванпосту: сховище, вузол мережі й резервне живлення.",
    ),
    "node": NodeSpec(
        name="Вузол",
        cost={"iron": 5},
        color=(120, 200, 255),
        max_hp=60.0,
        heat=4.0,
        link_range=8.0,
        supply_radius=4.0,
        description="Передає енергію й ресурси: з'єднується з вузлами поруч і живить будівлі в радіусі.",
    ),
    "geothermal": GeneratorSpec(
        name="Геотермальний генератор",
        cost={"iron": 15},
        color=(230, 90, 40),
        power_output=10.0,
        max_hp=120.0,
        heat=2.0,
        description="Відбирає енергію з електромагнітного поля планети.",
    ),
    "drill_1": DrillSpec(
        name="Бур",
        cost={"iron": 10},
        color=(255, 140, 0),
        requires_deposit=True,
        power_use=2.0,
        heat=3.0,
        rate=5,
        interval=1.0,
    ),
    "pulse": PulseSpec(
        name="Імпульсна установка",
        cost={"iron": 30, "crystal": 10},
        color=(240, 80, 160),
        max_hp=100.0,
        heat=4.0,
        power_use=10.0,
        capacity=600.0,
        fire_range=12.0,
        radius=3,
        strength=0.8,
        core_damage=150.0,
        description="Накопичує енергію і випускає імпульс у вибрану зону: випалює корозію та ранить ядро.",
    ),
    "megastructure": MegaSpec(
        name="Мегаструктура",
        cost={"iron": 40, "crystal": 20},
        color=(180, 60, 220),
        max_hp=500.0,
        heat=5.0,
        power_use=20.0,
        capacity=3000.0,
        description="Синхронізується з ядром планети: потребує величезного заряду енергії.",
    ),
}


class BuildingLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows)
        self._buildings = {}

    def _store(self, x, y, value):
        super()._store(x, y, value)
        if value is None:
            self._buildings.pop((x, y), None)
        else:
            self._buildings[(x, y)] = value

    def __len__(self):
        return len(self._buildings)

    def occupied(self):
        for (x, y), building in list(self._buildings.items()):
            yield x, y, building
