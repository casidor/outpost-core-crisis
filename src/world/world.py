import random

from src.world.buildings import BUILDING_TYPES, BuildingLayer
from src.world.config import WorldConfig
from src.world.corrosion import CorrosionLayer
from src.world.deposits import build_deposits
from src.world.heat import HeatLayer
from src.world.terrain import build_terrain

FIELD_WIDTH = 100
FIELD_HEIGHT = 100


class World:
    def __init__(self, cols, rows, terrain, deposits, buildings, seed, config=None):
        self.cols = cols
        self.rows = rows
        self.terrain = terrain
        self.deposits = deposits
        self.buildings = buildings
        self.heat = HeatLayer(cols, rows)
        self.corrosion = CorrosionLayer(cols, rows)
        self.seed = seed
        self.config = config or WorldConfig()

    def in_bounds(self, x, y):
        return 0 <= x < self.cols and 0 <= y < self.rows


def build_world(cols=FIELD_WIDTH, rows=FIELD_HEIGHT, seed=None, config=None):
    if seed is None:
        seed = random.randrange(2**32)
    config = config or WorldConfig()
    rng = random.Random(seed)
    terrain = build_terrain(cols, rows, rng, config)
    deposits = build_deposits(cols, rows, terrain, rng, config)
    buildings = BuildingLayer(cols, rows)
    _place_command_center(deposits, buildings, cols // 2, rows // 2)
    return World(cols, rows, terrain, deposits, buildings, seed, config)


def _place_command_center(deposits, buildings, x, y):
    if deposits.get(x, y) is not None:
        deposits.set(x, y, None)
    kind = "command_center"
    buildings.set(x, y, BUILDING_TYPES[kind].create(x, y))