import arcade

from src.game.network import distance
from src.ui.layer_renderer import TILE_SIZE, LayerRenderer
from src.world.buildings import BUILDING_TYPES

LINK_COLOR = arcade.types.Color(120, 220, 255, 220)
CONNECTION_COLOR = arcade.types.Color(120, 220, 255, 90)
PREVIEW_LINE_COLOR = arcade.types.Color(255, 255, 255, 140)
LINK_AREA_FILL = arcade.types.Color(255, 255, 255, 25)
LINK_AREA_EDGE = arcade.types.Color(255, 255, 255, 140)
SUPPLY_AREA_FILL = arcade.types.Color(120, 220, 255, 30)
SUPPLY_AREA_EDGE = arcade.types.Color(120, 220, 255, 130)
LINK_WIDTH = 2.0
CONNECTION_WIDTH = 1.0
EDGE_WIDTH = 1.5


class _Preview:
    def __init__(self, spec, x, y):
        self.spec = spec
        self.x = x
        self.y = y


def cells_in_radius(world, center_x, center_y, radius):
    reach = int(radius)
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            x, y = center_x + dx, center_y + dy
            if dx * dx + dy * dy <= radius * radius and world.in_bounds(x, y):
                yield x, y


def outline_points(cells):
    points = []
    for x, y in cells:
        left, bottom = x * TILE_SIZE, y * TILE_SIZE
        right, top = left + TILE_SIZE, bottom + TILE_SIZE
        if (x - 1, y) not in cells:
            points += [(left, bottom), (left, top)]
        if (x + 1, y) not in cells:
            points += [(right, bottom), (right, top)]
        if (x, y - 1) not in cells:
            points += [(left, bottom), (right, bottom)]
        if (x, y + 1) not in cells:
            points += [(left, top), (right, top)]
    return points


class NetworkRenderer(LayerRenderer):
    def __init__(self, world, network):
        super().__init__(world)
        self.network = network
        self._revision = None
        self._links = []
        self._connections = []
        self._nodes = []
        self._area_key = None
        self._area_fill = arcade.SpriteList()
        self._area_edge = []
        self._area_edge_color = SUPPLY_AREA_EDGE

    def _sync(self):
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

    def _center(self, building):
        return self.cell_center(building.x, building.y)

    def draw(self, zoom):
        changed = self._sync()
        if self._connections:
            arcade.draw_lines(self._connections, CONNECTION_COLOR, CONNECTION_WIDTH / zoom)
        if self._links:
            arcade.draw_lines(self._links, LINK_COLOR, LINK_WIDTH / zoom)
        return changed

    def draw_preview(self, tool, cell, zoom):
        if tool is None or cell is None:
            return
        spec = BUILDING_TYPES[tool]
        is_node = spec.link_range > 0
        key = (self._revision, tool, cell) if is_node else (self._revision, "supply")
        if key != self._area_key:
            self._area_key = key
            if is_node:
                cells = set(cells_in_radius(self.world, *cell, spec.link_range))
                self._build_area(cells, LINK_AREA_FILL, LINK_AREA_EDGE)
            else:
                cells = set()
                for node in self._nodes:
                    cells.update(
                        cells_in_radius(self.world, node.x, node.y, node.spec.supply_radius)
                    )
                self._build_area(cells, SUPPLY_AREA_FILL, SUPPLY_AREA_EDGE)
        self._area_fill.draw()
        if self._area_edge:
            arcade.draw_lines(self._area_edge, self._area_edge_color, EDGE_WIDTH / zoom)
        if is_node:
            self._draw_future_links(spec, cell, zoom)

    def _build_area(self, cells, fill, edge):
        self._area_fill = arcade.SpriteList()
        for x, y in cells:
            center_x, center_y = self.cell_center(x, y)
            self._area_fill.append(
                arcade.SpriteSolidColor(
                    TILE_SIZE, TILE_SIZE, center_x=center_x, center_y=center_y, color=fill
                )
            )
        self._area_edge = outline_points(cells)
        self._area_edge_color = edge

    def _draw_future_links(self, spec, cell, zoom):
        preview = _Preview(spec, *cell)
        center = self.cell_center(*cell)
        points = []
        for node in self._nodes:
            if distance(preview, node) <= max(spec.link_range, node.spec.link_range):
                points += [center, self._center(node)]
        if points:
            arcade.draw_lines(points, PREVIEW_LINE_COLOR, EDGE_WIDTH / zoom)
