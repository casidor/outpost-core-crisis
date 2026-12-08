"""Repair radius of a selected or about-to-be-placed repair station."""

from arcade.types import Color

from src.ui.render.area import Area, cells_in_radius
from src.ui.render.layer_renderer import LayerRenderer
from src.world.buildings import BUILDING_TYPES, RepairStation, RepairStationSpec
from src.world.world import World

RADIUS_FILL = Color(120, 230, 150, 30)
RADIUS_EDGE = Color(140, 240, 170, 180)

Cell = tuple[int, int]


class RadiusRenderer(LayerRenderer):
    def __init__(self, world: World) -> None:
        super().__init__(world)
        self._area = Area(RADIUS_FILL, RADIUS_EDGE)
        self._key: tuple[Cell, int] | None = None

    def draw(
        self, tool: str | None, hover: Cell | None, selected: Cell | None, line_width: float
    ) -> None:
        zone = self._zone(tool, hover, selected)
        if zone is None:
            return
        if zone != self._key:
            self._key = zone
            cell, radius = zone
            self._area.build(cells_in_radius(self.world, *cell, radius))
        self._area.draw(line_width)

    def _zone(
        self, tool: str | None, hover: Cell | None, selected: Cell | None
    ) -> tuple[Cell, int] | None:
        spec = BUILDING_TYPES.get(tool) if tool is not None else None
        if isinstance(spec, RepairStationSpec) and hover is not None:
            return hover, spec.radius
        if tool is None and selected is not None:
            building = self.world.buildings.get(*selected)
            if isinstance(building, RepairStation) and not building.ruined:
                return selected, building.spec.radius
        return None
