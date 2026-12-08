import arcade

from src.ui.render.layer_renderer import TILE_SIZE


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


class Area:
    def __init__(self, fill=None, edge=None):
        self.fill = fill
        self.edge = edge
        self._sprites = arcade.SpriteList()
        self._by_cell = {}
        self._outline = []

    def build(self, cells, fill=None, edge=None):
        cells = set(cells)
        if fill is not None and fill != self.fill:
            self.fill = fill
            for sprite in self._by_cell.values():
                sprite.color = fill
        self.edge = edge or self.edge
        self._sync_sprites(cells if self.fill is not None else set())
        self._outline = outline_points(cells) if self.edge is not None else []

    def clear(self):
        self._sync_sprites(set())
        self._outline = []

    def _sync_sprites(self, cells):
        for cell in [cell for cell in self._by_cell if cell not in cells]:
            self._by_cell.pop(cell).remove_from_sprite_lists()
        if self.fill is None:
            return
        for x, y in cells:
            if (x, y) in self._by_cell:
                continue
            sprite = arcade.SpriteSolidColor(
                TILE_SIZE,
                TILE_SIZE,
                center_x=x * TILE_SIZE + TILE_SIZE / 2,
                center_y=y * TILE_SIZE + TILE_SIZE / 2,
                color=self.fill,
            )
            self._sprites.append(sprite)
            self._by_cell[(x, y)] = sprite

    def draw(self, line_width):
        self._sprites.draw()
        if self._outline and self.edge is not None:
            arcade.draw_lines(self._outline, self.edge, line_width)
