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
ROCK_DENSITY = 0.07
SAFE_RADIUS = 3



class TerrainLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows, TILE_TYPES["ground"])


def is_buildable(tile):
    return TILE_BUILDABLE.get(tile, False)


def is_passable(tile):
    return TILE_PASSABLE.get(tile, False)


def build_terrain(cols, rows, rng):
    terrain = TerrainLayer(cols, rows)
    center_x, center_y = cols // 2, rows // 2
    for y in range(rows):
        for x in range(cols):
            on_border = x in (0, cols - 1) or y in (0, rows - 1)
            near_center = (
                abs(x - center_x) <= SAFE_RADIUS and abs(y - center_y) <= SAFE_RADIUS
            )
            if on_border or (not near_center and rng.random() < ROCK_DENSITY):
                terrain.set(x, y, TILE_TYPES["rock"])
    return terrain