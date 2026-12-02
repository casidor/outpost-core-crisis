from collections import deque

from src.balance import Terrain
from src.world.layer import Layer

TILE_TYPES = {
    "ground": 0,
    "rock": 1,
}
TILE_BUILDABLE = {
    TILE_TYPES["ground"]: True,
    TILE_TYPES["rock"]: False,
}
TILE_PASSABLE = {
    TILE_TYPES["ground"]: True,
    TILE_TYPES["rock"]: False,
}
TILE_SYMBOLS = {
    TILE_TYPES["ground"]: ".",
    TILE_TYPES["rock"]: "#",
}
SYMBOL_TILES = {symbol: tile for tile, symbol in TILE_SYMBOLS.items()}
NEIGHBORS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
NEIGHBORS_8 = tuple((dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)

RockMap = list[list[bool]]


class TerrainLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows, TILE_TYPES["ground"])


def is_buildable(tile):
    return TILE_BUILDABLE.get(tile, False)


def is_passable(tile):
    return TILE_PASSABLE.get(tile, False)


def build_terrain(cols, rows, rng, config):
    rock = [[rng.random() < config.rock_fill for _ in range(cols)] for _ in range(rows)]
    for _ in range(Terrain.SMOOTH_STEPS):
        rock = _smooth(rock)
    center = (cols // 2, rows // 2)
    _clear_safe_zone(rock, center)
    _fill_unreachable(rock, center)

    terrain = TerrainLayer(cols, rows)
    for y, row in enumerate(rock):
        for x, is_rock in enumerate(row):
            if is_rock:
                terrain.set(x, y, TILE_TYPES["rock"])
    return terrain


def _rock_neighbors(rock: RockMap, x: int, y: int) -> int:
    rows, cols = len(rock), len(rock[0])
    return sum(
        1
        for dx, dy in NEIGHBORS_8
        if 0 <= x + dx < cols and 0 <= y + dy < rows and rock[y + dy][x + dx]
    )


def _smooth(rock: RockMap) -> RockMap:
    smoothed = []
    for y, row in enumerate(rock):
        new_row = []
        for x, is_rock in enumerate(row):
            neighbors = _rock_neighbors(rock, x, y)
            limit = Terrain.ROCK_SURVIVE if is_rock else Terrain.ROCK_BIRTH
            new_row.append(neighbors >= limit)
        smoothed.append(new_row)
    return smoothed


def _clear_safe_zone(rock: RockMap, center: tuple[int, int]) -> None:
    cx, cy = center
    radius = Terrain.SAFE_RADIUS
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            inside = 0 <= y < len(rock) and 0 <= x < len(rock[0])
            if inside and (x - cx) ** 2 + (y - cy) ** 2 <= radius**2:
                rock[y][x] = False


def _fill_unreachable(rock: RockMap, start: tuple[int, int]) -> None:
    rows, cols = len(rock), len(rock[0])
    reached = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in NEIGHBORS_4:
            cell = (x + dx, y + dy)
            nx, ny = cell
            if 0 <= nx < cols and 0 <= ny < rows and not rock[ny][nx] and cell not in reached:
                reached.add(cell)
                queue.append(cell)
    for y in range(rows):
        for x in range(cols):
            if not rock[y][x] and (x, y) not in reached:
                rock[y][x] = True