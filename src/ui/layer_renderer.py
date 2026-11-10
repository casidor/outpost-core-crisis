TILE_SIZE = 32


class LayerRenderer:
    def __init__(self, world):
        self.world = world

    def cell_rect(self, x, y):
        return x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE

    def cell_center(self, x, y):
        return x * TILE_SIZE + TILE_SIZE / 2, y * TILE_SIZE + TILE_SIZE / 2