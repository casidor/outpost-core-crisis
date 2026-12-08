"""Dome outlines: bright for active shields, dim for broken ones."""

from arcade.types import Color

from src.ui.render.area import Area, cells_in_radius
from src.ui.render.layer_renderer import LayerRenderer
from src.world.buildings import Shield
from src.world.world import World

ACTIVE_FILL = Color(110, 200, 255, 22)
ACTIVE_EDGE = Color(130, 215, 255, 200)
DOWN_EDGE = Color(150, 160, 170, 90)


class ShieldRenderer(LayerRenderer):
    def __init__(self, world: World) -> None:
        super().__init__(world)
        self._active = Area(ACTIVE_FILL, ACTIVE_EDGE)
        self._down = Area(edge=DOWN_EDGE)
        self._key: frozenset[tuple[int, int, bool]] | None = None

    def draw(self, line_width: float) -> None:
        shields = [
            building
            for _, _, building in self.world.buildings
            if isinstance(building, Shield) and not building.ruined
        ]
        key = frozenset((shield.x, shield.y, shield.active) for shield in shields)
        if key != self._key:
            self._key = key
            self._rebuild(shields)
        self._down.draw(line_width)
        self._active.draw(line_width)

    def _rebuild(self, shields: list[Shield]) -> None:
        active: set[tuple[int, int]] = set()
        down: set[tuple[int, int]] = set()
        for shield in shields:
            cells = cells_in_radius(self.world, shield.x, shield.y, shield.spec.radius)
            (active if shield.active else down).update(cells)
        self._active.build(active)
        self._down.build(down - active)
