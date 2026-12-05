"""Terrain layer and cave generation with a cellular automaton."""

from collections import deque
from random import Random

from src.balance import Terrain
from src.world.config import WorldConfig
from src.world.layer import Cell, Layer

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


class TerrainLayer(Layer[int]):
    """Tile ids from TILE_TYPES; every cell starts as ground."""

    def __init__(self, cols: int, rows: int) -> None:
        super().__init__(cols, rows, TILE_TYPES["ground"])

    def tile(self, x: int, y: int) -> int:
        """Return the tile id of an in-bounds cell (never None, unlike get)."""
        value = self.get(x, y)
        if value is None:
            raise IndexError(f"cell ({x}, {y}) is out of bounds")
        return value


def is_buildable(tile: int | None) -> bool:
    """Return True if buildings may stand on this tile."""
    return TILE_BUILDABLE.get(tile, False) if tile is not None else False


def is_passable(tile: int | None) -> bool:
    """Return True if corrosion may grow through this tile."""
    return TILE_PASSABLE.get(tile, False) if tile is not None else False


def build_terrain(cols: int, rows: int, rng: Random, config: WorldConfig) -> TerrainLayer:
    """Generate cave-like rock formations that are fully connected to the map center.

    1. Fill cells with rock at random (chance = config.rock_fill).
    2. Smooth SMOOTH_STEPS times with a cellular automaton (see _smooth).
    3. Clear a round safe zone around the center for the command center.
    4. Turn every open cell the center cannot reach into rock, so no pocket is cut off.
    """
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
    """One automaton step: rock survives with >= ROCK_SURVIVE rock neighbors,
    ground turns into rock with >= ROCK_BIRTH of them (out of 8).
    """
    smoothed = []
    for y, row in enumerate(rock):
        new_row = []
        for x, is_rock in enumerate(row):
            neighbors = _rock_neighbors(rock, x, y)
            limit = Terrain.ROCK_SURVIVE if is_rock else Terrain.ROCK_BIRTH
            new_row.append(neighbors >= limit)
        smoothed.append(new_row)
    return smoothed


def _clear_safe_zone(rock: RockMap, center: Cell) -> None:
    cx, cy = center
    radius = Terrain.SAFE_RADIUS
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            inside = 0 <= y < len(rock) and 0 <= x < len(rock[0])
            if inside and (x - cx) ** 2 + (y - cy) ** 2 <= radius**2:
                rock[y][x] = False


def _fill_unreachable(rock: RockMap, start: Cell) -> None:
    """Breadth-first search from start over open cells; fill everything not reached."""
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
