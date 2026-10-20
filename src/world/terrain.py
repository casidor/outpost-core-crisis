from src.world.layer import Layer

TILE_TYPES = {
    "ground": 0,
    "rock": 1,
}


class TerrainLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows, TILE_TYPES["ground"])


def build_terrain(cols, rows):
    terrain = TerrainLayer(cols, rows)
    for y in range(rows):
        for x in range(cols):
            if x in (0, cols - 1) or y in (0, rows - 1):
                terrain.set(x, y, TILE_TYPES["rock"])
    return terrain