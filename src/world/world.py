from src.world.terrain import build_terrain

FIELD_WIDTH = 20
FIELD_HEIGHT = 20


class World:
    def __init__(self, cols, rows, terrain):
        self.cols = cols
        self.rows = rows
        self.terrain = terrain

    def in_bounds(self, x, y):
        return 0 <= x < self.cols and 0 <= y < self.rows


def build_world(cols=FIELD_WIDTH, rows=FIELD_HEIGHT):
    return World(cols, rows, build_terrain(cols, rows))