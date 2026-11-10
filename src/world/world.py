import random

from src.world.buildings import BuildingLayer
from src.world.deposits import build_deposits
from src.world.terrain import build_terrain

FIELD_WIDTH = 100
FIELD_HEIGHT = 100


class World:
    def __init__(self, cols, rows, terrain, deposits, buildings, seed):
        self.cols = cols
        self.rows = rows
        self.terrain = terrain
        self.deposits = deposits
        self.buildings = buildings
        self.seed = seed

    def in_bounds(self, x, y):
        return 0 <= x < self.cols and 0 <= y < self.rows


def build_world(cols=FIELD_WIDTH, rows=FIELD_HEIGHT, seed=None):
    if seed is None:
        seed = random.randrange(2**32)
    rng = random.Random(seed)
    terrain = build_terrain(cols, rows, rng)
    return World(
        cols,
        rows,
        terrain,
        build_deposits(cols, rows, terrain, rng),
        BuildingLayer(cols, rows),
        seed,
    )