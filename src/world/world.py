from src.world.buildings import BuildingLayer
from src.world.deposits import build_deposits
from src.world.terrain import build_terrain

FIELD_WIDTH = 20
FIELD_HEIGHT = 20


class World:
    def __init__(self, cols, rows, terrain, deposits, buildings):
        self.cols = cols
        self.rows = rows
        self.terrain = terrain
        self.deposits = deposits
        self.buildings = buildings

    def in_bounds(self, x, y):
        return 0 <= x < self.cols and 0 <= y < self.rows


def build_world(cols=FIELD_WIDTH, rows=FIELD_HEIGHT):
    return World(
        cols,
        rows,
        build_terrain(cols, rows),
        build_deposits(cols, rows),
        BuildingLayer(cols, rows),
    )