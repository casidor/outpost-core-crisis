"""Energy network: links between nodes, supply lines, and placement previews."""

import arcade

from src.game.network import NetworkSystem, Point, distance
from src.ui.render.area import Area, cells_in_radius
from src.ui.render.layer_renderer import LayerRenderer
from src.world.buildings import BUILDING_TYPES, Building, BuildingSpec
from src.world.layer import Cell
from src.world.world import World

LINK_COLOR = arcade.types.Color(120, 220, 255, 220)
CONNECTION_COLOR = arcade.types.Color(120, 220, 255, 90)
PREVIEW_LINE_COLOR = arcade.types.Color(255, 255, 255, 140)
LINK_AREA_EDGE = arcade.types.Color(255, 255, 255, 140)
SUPPLY_AREA_FILL = arcade.types.Color(120, 220, 255, 30)
SUPPLY_AREA_EDGE = arcade.types.Color(120, 220, 255, 130)
COVERED_FILL = arcade.types.Color(120, 220, 255, 18)
COVERED_EDGE = arcade.types.Color(120, 220, 255, 60)
NEW_SUPPLY_FILL = arcade.types.Color(120, 220, 255, 60)
NEW_SUPPLY_EDGE = arcade.types.Color(120, 220, 255, 170)
LINK_WIDTH = 2.0
CONNECTION_WIDTH = 1.0
EDGE_WIDTH = 1.5


Segments = list[tuple[float, float]]


class NetworkRenderer(LayerRenderer):
    """Draws the network; geometry is rebuilt only when its revision changes.

    While a building is being placed it also previews supply coverage and, for a
    node, the area it would supply and the links it would make.
    """

    def __init__(self, world: World, network: NetworkSystem) -> None:
        super().__init__(world)
        self.network = network
        self._revision: int | None = None
        self._links: Segments = []
        self._connections: Segments = []
        self._nodes: list[Building] = []
        self._coverage_key: tuple[int | None, bool] | None = None
        self._hover_key: tuple[int | None, str, Cell] | None = None
        self._covered: set[Cell] = set()
        self._coverage = Area()
        self._new_supply = Area(NEW_SUPPLY_FILL, NEW_SUPPLY_EDGE)
        self._link_area = Area(edge=LINK_AREA_EDGE)

    def _sync(self) -> bool:
        """Rebuild line segments if the network changed; returns True if it did."""
        networks = self.network.networks
        if self._revision == self.network.revision:
            return False
        self._revision = self.network.revision
        self._links = []
        self._connections = []
        self._nodes = []
        for network in networks:
            self._nodes.extend(network.nodes)
            for a, b in network.links:
                self._links += [self._center(a), self._center(b)]
            for supplier, building in network.connections:
                self._connections += [self._center(supplier), self._center(building)]
        return True

    def _center(self, building: Building) -> tuple[float, float]:
        return self.cell_center(building.x, building.y)

    def draw(self, zoom: float) -> bool:
        """Draw links and supply lines; returns True if the network changed."""
        changed = self._sync()
        if self._connections:
            arcade.draw_lines(self._connections, CONNECTION_COLOR, CONNECTION_WIDTH / zoom)
        if self._links:
            arcade.draw_lines(self._links, LINK_COLOR, LINK_WIDTH / zoom)
        return changed

    def draw_preview(self, tool: str | None, cell: Cell | None, zoom: float) -> None:
        """Coverage preview while placing tool; nodes also show new supply and links."""
        if tool is None or cell is None:
            return
        spec = BUILDING_TYPES[tool]
        is_node = spec.link_range > 0
        coverage_key = (self._revision, is_node)
        if coverage_key != self._coverage_key:
            self._coverage_key = coverage_key
            self._hover_key = None
            self._build_coverage(is_node)
        if is_node:
            hover_key = (self._revision, tool, cell)
            if hover_key != self._hover_key:
                self._hover_key = hover_key
                self._build_node_areas(spec, cell)
        line_width = EDGE_WIDTH / zoom
        self._coverage.draw(line_width)
        if is_node:
            self._new_supply.draw(line_width)
            self._link_area.draw(line_width)
            self._draw_future_links(spec, cell, zoom)

    def _build_coverage(self, is_node: bool) -> None:
        covered: set[Cell] = set()
        for node in self._nodes:
            covered.update(
                cells_in_radius(self.world, node.x, node.y, node.spec.supply_radius)
            )
        self._covered = covered
        if is_node:
            self._coverage.build(covered, COVERED_FILL, COVERED_EDGE)
        else:
            self._coverage.build(covered, SUPPLY_AREA_FILL, SUPPLY_AREA_EDGE)

    def _build_node_areas(self, spec: BuildingSpec, cell: Cell) -> None:
        x, y = cell
        supply = set(cells_in_radius(self.world, x, y, spec.supply_radius))
        self._new_supply.build(supply - self._covered)
        self._link_area.build(cells_in_radius(self.world, x, y, spec.link_range))

    def _draw_future_links(self, spec: BuildingSpec, cell: Cell, zoom: float) -> None:
        preview = Point(*cell)
        center = self.cell_center(*cell)
        points: Segments = []
        for node in self._nodes:
            if distance(preview, node) <= max(spec.link_range, node.spec.link_range):
                points += [center, self._center(node)]
        if points:
            arcade.draw_lines(points, PREVIEW_LINE_COLOR, EDGE_WIDTH / zoom)
