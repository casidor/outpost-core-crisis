"""Shared fixtures: a small hand-made world with no window and no map generation."""

from collections.abc import Callable
from random import Random

import pytest

from src.game.corrosion import CorrosionSystem
from src.game.state import GameState
from src.world.buildings import BUILDING_TYPES, Building, BuildingLayer
from src.world.deposits import DepositLayer
from src.world.terrain import SYMBOL_TILES, TerrainLayer
from src.world.world import World

Place = Callable[[str, int, int], Building]

OPEN_FIELD = [
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
    "........",
]


def make_world(rows: list[str]) -> World:
    """Build a world from text rows: '.' is ground, '#' is rock, rows[y][x] is a cell."""
    width, height = len(rows[0]), len(rows)
    terrain = TerrainLayer(width, height)
    for y, row in enumerate(rows):
        for x, symbol in enumerate(row):
            terrain.set(x, y, SYMBOL_TILES[symbol])
    deposits = DepositLayer(width, height)
    buildings = BuildingLayer(width, height)
    return World(width, height, terrain, deposits, buildings, seed=0)


@pytest.fixture
def world() -> World:
    """An empty 8x8 field of ground."""
    return make_world(OPEN_FIELD)


@pytest.fixture
def state(world: World) -> GameState:
    """A fresh match over the world fixture."""
    return GameState(world)


@pytest.fixture
def corrosion(world: World) -> CorrosionSystem:
    """Corrosion system with a fixed seed, so path noise is the same every run."""
    return CorrosionSystem(world, Random(0))


@pytest.fixture
def place(world: World) -> Place:
    """Function that puts a ready building of a kind on (x, y) and returns it."""

    def place_building(kind: str, x: int, y: int) -> Building:
        building = BUILDING_TYPES[kind].create(x, y)
        world.buildings.set(x, y, building)
        return building

    return place_building
