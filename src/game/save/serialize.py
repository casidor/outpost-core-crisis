"""Conversion of the game state to and from save data."""

from typing import Any

from src.game.director.state import DirectorState
from src.game.state import GameState, Status
from src.game.stock import Stock
from src.world.buildings import BUILDING_TYPES, BuildingLayer
from src.world.config import WorldConfig
from src.world.deposits import Deposit, DepositLayer
from src.world.terrain import SYMBOL_TILES, TILE_SYMBOLS, TerrainLayer
from src.world.world import World

SAVE_VERSION = 2

SaveData = dict[str, Any]


class SaveError(Exception):
    """Base for every problem with a save file; the UI catches this one."""


class CorruptSaveError(SaveError):
    """The file is not valid JSON or misses required fields."""


class SaveVersionError(SaveError):
    """The save was written by a format version this build cannot read."""


def state_to_dict(state: GameState) -> SaveData:
    """Turn the whole match into JSON-ready data; every class saves its own part."""
    world = state.world
    return {
        "version": SAVE_VERSION,
        "seed": world.seed,
        "config": world.config.to_dict(),
        "elapsed": state.elapsed,
        "threat": state.threat,
        "director": state.director.to_dict(),
        "status": state.status.value,
        "resources": dict(state.stock.amounts),
        "targets": dict(state.targets),
        "terrain": _terrain_rows(world),
        "deposits": [
            {"x": x, "y": y, **deposit.to_dict()}
            for x, y, deposit in world.deposits.occupied()
        ],
        "buildings": [building.to_dict() for _, _, building in world.buildings.occupied()],
        "corrosion": world.corrosion.to_dict(),
    }


def state_from_dict(data: SaveData) -> GameState:
    """Rebuild a match from saved data; raises a SaveError subclass if unusable."""
    if not isinstance(data, dict):
        raise CorruptSaveError("Файл збереження пошкоджено")
    if data.get("version") != SAVE_VERSION:
        raise SaveVersionError("Непідтримувана версія збереження")
    terrain = _read_terrain(data["terrain"])
    cols, rows = terrain.cols, terrain.rows
    world = World(
        cols,
        rows,
        terrain,
        _read_deposits(data["deposits"], cols, rows),
        _read_buildings(data["buildings"], cols, rows),
        data["seed"],
        WorldConfig.from_dict(data.get("config", {})),
    )
    world.corrosion.restore(data["corrosion"])
    state = GameState(world)
    state.stock = Stock(data["resources"])
    state.targets.update(data["targets"])
    state.elapsed = data["elapsed"]
    state.threat = data["threat"]
    state.director = DirectorState.from_dict(data.get("director", {}))
    state.status = Status(data["status"])
    return state


def _terrain_rows(world: World) -> list[str]:
    return [
        "".join(TILE_SYMBOLS[world.terrain.tile(x, y)] for x in range(world.cols))
        for y in reversed(range(world.rows))
    ]


def _read_terrain(rows: list[str]) -> TerrainLayer:
    terrain = TerrainLayer(len(rows[0]), len(rows))
    for y, line in enumerate(reversed(rows)):
        for x, symbol in enumerate(line):
            terrain.set(x, y, SYMBOL_TILES[symbol])
    return terrain


def _read_deposits(items: list[SaveData], cols: int, rows: int) -> DepositLayer:
    deposits = DepositLayer(cols, rows)
    for item in items:
        deposits.set(item["x"], item["y"], Deposit.from_dict(item))
    return deposits


def _read_buildings(items: list[SaveData], cols: int, rows: int) -> BuildingLayer:
    buildings = BuildingLayer(cols, rows)
    for item in items:
        building = BUILDING_TYPES[item["kind"]].create(item["x"], item["y"])
        building.restore(item)
        buildings.set(building.x, building.y, building)
    return buildings
