from collections.abc import Callable
from dataclasses import dataclass, field

import arcade
from arcade.types import Color

from src.game.state import RESOURCE_NAMES
from src.ui.deposit_renderer import deposit_color
from src.ui.terrain_renderer import tile_color
from src.world.buildings import Drill
from src.world.terrain import TILE_TYPES, is_buildable

TERRAIN_NAMES = {
    TILE_TYPES["ground"]: "Ґрунт",
    TILE_TYPES["rock"]: "Скеля",
}
DEFAULT_COLOR = arcade.color.GRAY


@dataclass
class Description:
    title: str
    color: Color
    lines: list[str] = field(default_factory=list)
    actions: list[tuple[str, Callable]] = field(default_factory=list)


class Describer:
    def describe(self, value, world, cell, /):
        return Description(
            title=self.title(value),
            color=self.color(value),
            lines=self.lines(value, world, cell),
            actions=self.actions(value, world, cell),
        )

    def title(self, value, /):
        raise NotImplementedError

    def color(self, value, /):
        return DEFAULT_COLOR

    def lines(self, value, world, cell, /):
        return []

    def actions(self, value, world, cell, /):
        return []


class TerrainDescriber(Describer):
    def title(self, tile, /):
        return TERRAIN_NAMES.get(tile, "Невідомо")

    def color(self, tile, /):
        return tile_color(tile)

    def lines(self, tile, world, cell, /):
        return ["Можна будувати" if is_buildable(tile) else "Будувати не можна"]


class DepositDescriber(Describer):
    def title(self, deposit, /):
        return RESOURCE_NAMES.get(deposit.kind, deposit.kind)

    def color(self, deposit, /):
        return deposit_color(deposit)

    def lines(self, deposit, world, cell, /):
        lines = [f"Запас: {deposit.amount} / {deposit.capacity}"]
        if deposit.depleted:
            lines.append("Вичерпано")
        return lines


class BuildingDescriber(Describer):
    def title(self, building, /):
        return building.spec.name

    def color(self, building, /):
        return Color(*building.spec.color)

    def lines(self, building, world, cell, /):
        cost = ", ".join(
            f"{amount} {RESOURCE_NAMES[resource]}"
            for resource, amount in building.spec.cost.items()
        )
        return [f"Вартість: {cost}"] if cost else []


class DrillDescriber(BuildingDescriber):
    def lines(self, drill, world, cell, /):
        spec = drill.spec
        lines = super().lines(drill, world, cell)
        lines.append(f"Видобуток: {spec.rate} за {spec.interval:g} с")
        deposit = world.deposits.get(*cell)
        if deposit is None or deposit.depleted:
            lines.append("Простоює: родовище вичерпано")
        return lines


TERRAIN_DESCRIBER = TerrainDescriber()
DEPOSIT_DESCRIBER = DepositDescriber()
BUILDING_DESCRIBER = BuildingDescriber()
BUILDING_DESCRIBERS = {
    Drill: DrillDescriber(),
}


def building_describer(building):
    for cls in type(building).__mro__:
        if cls in BUILDING_DESCRIBERS:
            return BUILDING_DESCRIBERS[cls]
    return BUILDING_DESCRIBER


@dataclass(frozen=True)
class InspectorTab:
    name: str
    icon: str
    layer: Callable
    describer: Callable

    def value(self, world, cell):
        return self.layer(world).get(*cell)


TABS = [
    InspectorTab("Ґрунт", "Ґ", lambda world: world.terrain, lambda tile: TERRAIN_DESCRIBER),
    InspectorTab("Родовище", "Р", lambda world: world.deposits, lambda deposit: DEPOSIT_DESCRIBER),
    InspectorTab("Будівля", "Б", lambda world: world.buildings, building_describer),
]
