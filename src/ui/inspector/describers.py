"""What the inspector shows for each kind of thing in a cell, one describer per kind.

A describer turns a value (a tile, a deposit, a building...) into a Description:
title, colour, picture, gauges, text lines and action buttons. Building
describers form a hierarchy that mirrors the building classes.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Generic, Protocol, TypeVar

import arcade
from arcade.types import Color

from src.game.building_manager import restore_cost
from src.game.network import NetworkCell, NetworkSystem
from src.ui.graphics import sprites
from src.ui.names import building_name, format_cost, resource_name
from src.ui.render.building_renderer import SPRITE_KINDS
from src.ui.render.corrosion_renderer import corrosion_color
from src.ui.render.deposit_renderer import deposit_color, deposit_texture
from src.ui.render.heat_renderer import heat_color
from src.ui.render.terrain_renderer import tile_color
from src.ui.theme import BLUE, GREEN, ORANGE, VIOLET
from src.world.buildings import (
    Building,
    ChargeableBuilding,
    Drill,
    Processor,
    PulseEmitter,
    RepairStation,
    Shield,
)
from src.world.buildings.specs import ProcessorSpec
from src.world.corrosion import damage_rate
from src.world.deposits import Deposit
from src.world.layer import Cell
from src.world.terrain import TILE_TYPES, is_buildable
from src.world.world import World

V = TypeVar("V")
B = TypeVar("B", bound=Building[Any])
C = TypeVar("C", bound=ChargeableBuilding[Any])

TERRAIN_NAMES = {
    TILE_TYPES["ground"]: "Ґрунт",
    TILE_TYPES["rock"]: "Скеля",
}
DEFAULT_COLOR = arcade.color.GRAY
NETWORK_COLOR = Color(120, 220, 255)


@dataclass(frozen=True)
class Gauge:
    """A labelled meter: value is 0..1, text is shown to its right."""

    label: str
    value: float
    color: Color
    text: str


@dataclass
class Description:
    """Everything the inspector panel shows for one value."""

    title: str
    color: Color
    image: arcade.Texture | None = None
    gauges: list[Gauge] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)
    actions: list[tuple[str, str]] = field(default_factory=list)


class Describer(Generic[V]):
    """Builds a Description from parts; subclasses override only the parts they need."""

    def describe(self, value: V, world: World, cell: Cell, /) -> Description:
        return Description(
            title=self.title(value),
            color=self.color(value),
            image=self.image(value, cell),
            gauges=self.gauges(value, world, cell),
            lines=self.lines(value, world, cell),
            actions=self.actions(value, world, cell),
        )

    def image(self, value: V, cell: Cell, /) -> arcade.Texture | None:
        return None

    def gauges(self, value: V, world: World, cell: Cell, /) -> list[Gauge]:
        return []

    def title(self, value: V, /) -> str:
        raise NotImplementedError

    def color(self, value: V, /) -> Color:
        return DEFAULT_COLOR

    def lines(self, value: V, world: World, cell: Cell, /) -> list[str]:
        return []

    def actions(self, value: V, world: World, cell: Cell, /) -> list[tuple[str, str]]:
        """(button text, command name) pairs; commands are run by the inspector."""
        return []


class TerrainDescriber(Describer[int]):
    def title(self, tile: int, /) -> str:
        return TERRAIN_NAMES.get(tile, "Невідомо")

    def color(self, tile: int, /) -> Color:
        return tile_color(tile)

    def lines(self, tile: int, world: World, cell: Cell, /) -> list[str]:
        return ["Можна будувати" if is_buildable(tile) else "Будувати не можна"]


class DepositDescriber(Describer[Deposit]):
    def title(self, deposit: Deposit, /) -> str:
        return resource_name(deposit.kind)

    def color(self, deposit: Deposit, /) -> Color:
        return deposit_color(deposit)

    def image(self, deposit: Deposit, cell: Cell, /) -> arcade.Texture:
        return deposit_texture(deposit, *cell)

    def lines(self, deposit: Deposit, world: World, cell: Cell, /) -> list[str]:
        lines = [f"Запас: {deposit.amount} / {deposit.capacity}"]
        if deposit.depleted:
            lines.append("Вичерпано")
        return lines


class BuildingDescriber(Describer[B]):
    """Common part for all buildings: durability, power, cost and basic actions.

    Generic over the building class, so a subclass such as DrillDescriber gets a
    Drill and can use its fields with full type checking.
    """

    def title(self, building: B, /) -> str:
        return building_name(building.spec.kind)

    def color(self, building: B, /) -> Color:
        return Color(*building.spec.color)

    def image(self, building: B, cell: Cell, /) -> arcade.Texture:
        kind = SPRITE_KINDS.get(building.kind, building.kind)
        return sprites.ruin(kind) if building.ruined else sprites.building(kind, 0)

    def gauges(self, building: B, world: World, cell: Cell, /) -> list[Gauge]:
        if building.ruined:
            return []
        gauges = [
            Gauge(
                "Міцність",
                building.hp / building.max_hp,
                GREEN,
                f"{building.hp:.0f}/{building.max_hp:.0f}",
            )
        ]
        spec = building.spec
        if spec.power_use > 0 and building.enabled and building.network is not None:
            received = spec.power_use * building.power
            gauges.append(
                Gauge("Живлення", building.power, BLUE, f"{received:.1f}/{spec.power_use:g}")
            )
        return gauges

    def lines(self, building: B, world: World, cell: Cell, /) -> list[str]:
        cost = format_cost(building.spec.cost)
        lines = [f"Вартість: {cost}"] if cost else []
        if building.ruined:
            restore = format_cost(restore_cost(building.spec))
            return lines + ["Зруйновано: не працює", f"Відновлення: {restore}"]
        return lines + power_lines(building)

    def actions(
        self, building: B, world: World, cell: Cell, /
    ) -> list[tuple[str, str]]:
        actions = []
        if building.ruined:
            actions.append(("Відновити", "restore"))
        elif building.switchable:
            actions.append(("Вимкнути" if building.enabled else "Увімкнути", "toggle"))
        if building.removable:
            actions.append(("Знести", "demolish"))
        return actions


def power_lines(building: Building[Any]) -> list[str]:
    spec = building.spec
    if not building.enabled:
        return ["Вимкнено"]
    if building.network is None and not building.is_node:
        return ["Не підключено до мережі"]
    lines: list[str] = []
    if spec.power_output > 0:
        if building.power_output > 0:
            lines.append(f"Виробляє: {building.power_output:g}")
        elif building.idle_reason is not None:
            lines.append(f"Не виробляє: {building.idle_reason}")
    return lines


class DrillDescriber(BuildingDescriber[Drill]):
    def lines(self, drill: Drill, world: World, cell: Cell, /) -> list[str]:
        spec = drill.spec
        lines = super().lines(drill, world, cell)
        lines.append(f"Видобуток: {spec.rate} за {spec.interval:g} с")
        deposit = world.deposits.get(*cell)
        if not drill.enabled:
            return lines
        if deposit is None or deposit.depleted:
            lines.append("Простоює: родовище вичерпано")
        elif drill.idle_reason is not None:
            lines.append(f"Простоює: {drill.idle_reason.lower()}")
        return lines


WAITING_TEXTS = {
    "target": "Простоює: ціль виробництва виконано",
    "inputs": "Простоює: бракує сировини",
}


def recipe_text(spec: ProcessorSpec) -> str:
    """"2 A + 1 B → 1 C за 4 с" from a processor recipe."""
    inputs = " + ".join(f"{amount} {resource_name(kind)}" for kind, amount in spec.inputs.items())
    outputs = " + ".join(f"{amount} {resource_name(kind)}" for kind, amount in spec.outputs.items())
    return f"{inputs} → {outputs} за {spec.duration:g} с"


class ProcessorDescriber(BuildingDescriber[Processor]):
    def gauges(self, processor: Processor, world: World, cell: Cell, /) -> list[Gauge]:
        gauges = super().gauges(processor, world, cell)
        if processor.working and processor.enabled and not processor.ruined:
            gauges.append(Gauge("Обробка", processor.progress, ORANGE, f"{processor.progress:.0%}"))
        return gauges

    def lines(self, processor: Processor, world: World, cell: Cell, /) -> list[str]:
        lines = super().lines(processor, world, cell)
        if processor.ruined:
            return lines
        lines.append(f"Рецепт: {recipe_text(processor.spec)}")
        if not processor.enabled:
            return lines
        if processor.idle_reason is not None:
            lines.append(f"Простоює: {processor.idle_reason.lower()}")
        elif not processor.working and processor.waiting in WAITING_TEXTS:
            lines.append(WAITING_TEXTS[processor.waiting])
        return lines


class ChargeableDescriber(BuildingDescriber[C]):
    def gauges(self, building: C, world: World, cell: Cell, /) -> list[Gauge]:
        gauges = super().gauges(building, world, cell)
        if not building.ruined:
            share = building.charge / building.capacity
            text = f"{building.charge:.0f}/{building.capacity:.0f}"
            gauges.append(Gauge("Заряд", share, VIOLET, text))
        return gauges

    def lines(self, building: C, world: World, cell: Cell, /) -> list[str]:
        lines = super().lines(building, world, cell)
        if building.ruined:
            return lines
        if building.full:
            lines.append("Заряджено")
        return lines


class PulseDescriber(ChargeableDescriber[PulseEmitter]):
    def lines(self, emitter: PulseEmitter, world: World, cell: Cell, /) -> list[str]:
        spec = emitter.spec
        lines = super().lines(emitter, world, cell)
        if not emitter.ruined:
            lines.append(f"Дальність: {spec.fire_range:g}, зона: {spec.radius}")
        return lines

    def actions(
        self, emitter: PulseEmitter, world: World, cell: Cell, /
    ) -> list[tuple[str, str]]:
        actions = super().actions(emitter, world, cell)
        if emitter.ruined:
            return actions
        return [("Імпульс", "aim"), *actions]


class ShieldDescriber(BuildingDescriber[Shield]):
    def gauges(self, shield: Shield, world: World, cell: Cell, /) -> list[Gauge]:
        gauges = super().gauges(shield, world, cell)
        if not shield.ruined:
            text = f"{shield.charge:.0f}/{shield.capacity:.0f}"
            gauges.append(Gauge("Купол", shield.charge / shield.capacity, BLUE, text))
        return gauges

    def lines(self, shield: Shield, world: World, cell: Cell, /) -> list[str]:
        lines = super().lines(shield, world, cell)
        if shield.ruined:
            return lines
        if shield.cooldown_left > 0:
            lines.append(f"Пробито: пауза {shield.cooldown_left:.0f} с")
        elif shield.broken:
            lines.append(f"Заряджається: {shield.charge / shield.capacity:.0%}")
        elif shield.active:
            lines.append("Купол активний")
        lines.append(f"Радіус: {shield.spec.radius}")
        return lines


class RepairStationDescriber(BuildingDescriber[RepairStation]):
    def lines(self, station: RepairStation, world: World, cell: Cell, /) -> list[str]:
        lines = super().lines(station, world, cell)
        if station.ruined or not station.enabled:
            return lines
        spec = station.spec
        if station.patients:
            lines.append(f"Лікує: {station.patients} спор.")
        else:
            lines.append("Простоює: усі поруч цілі")
        lines.append(f"+{spec.heal_fraction:.0%} HP кожні {spec.interval:g} с, радіус {spec.radius}")
        return lines


class NetworkDescriber(Describer[NetworkCell]):
    """Which network and node would power a building on this cell."""

    def title(self, cell: NetworkCell, /) -> str:
        return "Мережа" if cell.network is not None else "Поза мережею"

    def color(self, cell: NetworkCell, /) -> Color:
        return NETWORK_COLOR if cell.network is not None else DEFAULT_COLOR

    def lines(self, cell: NetworkCell, world: World, position: Cell, /) -> list[str]:
        network, supplier = cell
        if network is None or supplier is None:
            return ["Клітинка не в радіусі жодного вузла"]
        buildings = len(network.members) - len(network.nodes)
        return [
            f"Від: {building_name(supplier.spec.kind)} ({supplier.x}, {supplier.y})",
            f"Спожито: {network.consumed:g} / вироблено: {network.produced:g}",
            f"Живлення: {network.supply:.0%}",
            f"Вузлів: {len(network.nodes)}, будівель: {buildings}",
            "Сховище: є" if network.has_storage else "Сховище: немає",
        ]


class CorrosionDescriber(Describer[float]):
    def title(self, intensity: float, /) -> str:
        return "Корозія"

    def color(self, intensity: float, /) -> Color:
        return corrosion_color(intensity)

    def lines(self, intensity: float, world: World, cell: Cell, /) -> list[str]:
        lines = [f"Уражено: {intensity:.0%}"]
        core = world.corrosion.core_at(*cell)
        if core is not None:
            lines.append(f"Ядро корозії: {core.hp:.0f}/{core.max_hp:.0f} HP")
        elif world.corrosion.head_at(*cell):
            lines.append("Голова щупальця: рухається до найактивнішої споруди")
        elif world.corrosion.withering(*cell):
            lines.append("Відмирає")
        elif intensity < 1.0:
            lines.append("Росте")
        building = world.buildings[cell]
        if building is not None:
            rate = damage_rate(intensity, world.corrosion.head_at(*cell))
            lines.append(f"Шкода будівлі: {rate:.1f} HP/с")
        return lines


class HeatDescriber(Describer[float]):
    def title(self, heat: float, /) -> str:
        return "Тепло"

    def color(self, heat: float, /) -> Color:
        return heat_color(heat)

    def lines(self, heat: float, world: World, cell: Cell, /) -> list[str]:
        if heat <= 0:
            return ["Тут тихо"]
        return [f"Рівень: {heat:.1f}", "Активні споруди притягують корозію"]


TERRAIN_DESCRIBER = TerrainDescriber()
DEPOSIT_DESCRIBER = DepositDescriber()
BUILDING_DESCRIBER: BuildingDescriber[Building[Any]] = BuildingDescriber()
NETWORK_DESCRIBER = NetworkDescriber()
CORROSION_DESCRIBER = CorrosionDescriber()
HEAT_DESCRIBER = HeatDescriber()
BUILDING_DESCRIBERS: dict[type, BuildingDescriber[Any]] = {
    Drill: DrillDescriber(),
    Processor: ProcessorDescriber(),
    ChargeableBuilding: ChargeableDescriber(),
    PulseEmitter: PulseDescriber(),
    Shield: ShieldDescriber(),
    RepairStation: RepairStationDescriber(),
}


def building_describer(building: Building[Any]) -> BuildingDescriber[Any]:
    """Most specific describer by class hierarchy, e.g. Shield before Chargeable."""
    for cls in type(building).__mro__:
        if cls in BUILDING_DESCRIBERS:
            return BUILDING_DESCRIBERS[cls]
    return BUILDING_DESCRIBER


class CellSource(Protocol):
    """Anything that answers "what is at (x, y)": a world layer or the network."""

    def get(self, x: int, y: int) -> Any: ...


@dataclass(frozen=True)
class InspectorTab:
    """One inspector tab: where its values come from and how to describe them.

    Tabs hold values of different types (tile, deposit, building...), so the value
    is Any here; each describer then works with its own concrete type.
    """

    name: str
    icon: str
    color: Color
    layer: Callable[[World, NetworkSystem], CellSource]
    describer: Callable[[Any], Describer[Any]]
    auto: bool = True
    empty: str = "Порожньо"

    def value(self, world: World, network: NetworkSystem, cell: Cell) -> Any:
        """Value of this tab at cell, or None if there is nothing."""
        return self.layer(world, network).get(*cell)


TABS = [
    InspectorTab(
        "Ґрунт", "terrain", Color(190, 160, 120), lambda world, network: world.terrain, lambda tile: TERRAIN_DESCRIBER
    ),
    InspectorTab(
        "Родовище",
        "deposit",
        Color(230, 190, 80),
        lambda world, network: world.deposits,
        lambda deposit: DEPOSIT_DESCRIBER,
    ),
    InspectorTab(
        "Будівля", "building", ORANGE, lambda world, network: world.buildings, building_describer
    ),
    InspectorTab(
        "Мережа",
        "network",
        BLUE,
        lambda world, network: network,
        lambda cell: NETWORK_DESCRIBER,
        auto=False,
    ),
    InspectorTab(
        "Корозія",
        "corrosion",
        VIOLET,
        lambda world, network: world.corrosion,
        lambda intensity: CORROSION_DESCRIBER,
        auto=False,
        empty="Чисто",
    ),
    InspectorTab(
        "Тепло",
        "heat",
        Color(235, 90, 80),
        lambda world, network: world.heat,
        lambda heat: HEAT_DESCRIBER,
        auto=False,
    ),
]
