"""The World aggregate: all layers of one map plus the world generator entry point."""

import random

from src.world.buildings import BUILDING_TYPES, BuildingLayer
from src.world.config import WorldConfig
from src.world.corrosion import CorrosionLayer
from src.world.deposits import DepositLayer, build_deposits
from src.world.heat import HeatLayer
from src.world.terrain import TerrainLayer, build_terrain

FIELD_WIDTH = 100
FIELD_HEIGHT = 100


class World:
    """All layers of one map, bottom to top: terrain, deposits, buildings, corrosion.

    The heat layer is derived from buildings and rebuilt by the heat system.
    """

    def __init__(
        self,
        cols: int,
        rows: int,
        terrain: TerrainLayer,
        deposits: DepositLayer,
        buildings: BuildingLayer,
        seed: int,
        config: WorldConfig | None = None,
    ) -> None:
        self.cols = cols
        self.rows = rows
        self.terrain = terrain
        self.deposits = deposits
        self.buildings = buildings
        self.heat = HeatLayer(cols, rows)
        self.corrosion = CorrosionLayer(cols, rows)
        self.seed = seed
        self.config = config or WorldConfig()

    def in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) lies on the map."""
        return 0 <= x < self.cols and 0 <= y < self.rows


def build_world(
    cols: int = FIELD_WIDTH,
    rows: int = FIELD_HEIGHT,
    seed: int | None = None,
    config: WorldConfig | None = None,
) -> World:
    """Generate a new world; the same seed and config always give the same map."""
    if seed is None:
        seed = random.randrange(2**32)
    config = config or WorldConfig()
    rng = random.Random(seed)
    terrain = build_terrain(cols, rows, rng, config)
    deposits = build_deposits(cols, rows, terrain, rng, config)
    buildings = BuildingLayer(cols, rows)
    _place_command_center(deposits, buildings, cols // 2, rows // 2)
    return World(cols, rows, terrain, deposits, buildings, seed, config)


def _place_command_center(
    deposits: DepositLayer, buildings: BuildingLayer, x: int, y: int
) -> None:
    if deposits.get(x, y) is not None:
        deposits.set(x, y, None)
    kind = "command_center"
    buildings.set(x, y, BUILDING_TYPES[kind].create(x, y))
