"""Radius of a selected or about-to-be-placed repair station or dome shield."""

from arcade.types import Color

from src.ui.render.area import Area, cells_in_radius
from src.ui.render.layer_renderer import LayerRenderer
from src.world.buildings import (
    BUILDING_TYPES,
    BuildingSpec,
    RepairStation,
    RepairStationSpec,
    Shield,
    ShieldSpec,
)
from src.world.world import World

REPAIR_FILL = Color(120, 230, 150, 30)
REPAIR_EDGE = Color(140, 240, 170, 180)
SHIELD_FILL = Color(110, 200, 255, 30)
SHIELD_EDGE = Color(130, 215, 255, 180)

Cell = tuple[int, int]
Zone = tuple[Cell, int, bool]
"""(centre, radius, is_shield)."""


def _radius_of(spec: BuildingSpec | None) -> tuple[int, bool] | None:
    """Radius worth previewing for this spec and whether it is a dome."""
    if isinstance(spec, ShieldSpec):
        return spec.radius, True
    if isinstance(spec, RepairStationSpec):
        return spec.radius, False
    return None


class RadiusRenderer(LayerRenderer):
    def __init__(self, world: World) -> None:
        super().__init__(world)
        self._repair = Area(REPAIR_FILL, REPAIR_EDGE)
        self._shield = Area(SHIELD_FILL, SHIELD_EDGE)
        self._key: Zone | None = None

    def draw(
        self, tool: str | None, hover: Cell | None, selected: Cell | None, line_width: float
    ) -> None:
        zone = self._zone(tool, hover, selected)
        if zone is None:
            return
        cell, radius, is_shield = zone
        area = self._shield if is_shield else self._repair
        if zone != self._key:
            self._key = zone
            area.build(cells_in_radius(self.world, *cell, radius))
        area.draw(line_width)

    def _zone(self, tool: str | None, hover: Cell | None, selected: Cell | None) -> Zone | None:
        if tool is not None:
            found = _radius_of(BUILDING_TYPES.get(tool))
            if found is None or hover is None:
                return None
            return (hover, *found)
        if selected is not None:
            building = self.world.buildings.get(*selected)
            if isinstance(building, (RepairStation, Shield)) and not building.ruined:
                found = _radius_of(building.spec)
                if found is not None:
                    return (selected, *found)
        return None
