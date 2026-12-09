"""Where new corrosion cores may appear."""

import math
from random import Random

from src.balance import Corrosion, Director
from src.game.corrosion.pathing import passable
from src.world.world import World

Cell = tuple[int, int]


def find_core_cell(
    world: World,
    rng: Random,
    min_distance: float = Corrosion.SPAWN_DISTANCE,
    max_distance: float = math.inf,
) -> Cell | None:
    """Pick a free cell for a new corrosion core.

    The cell must be passable, empty, min_distance..max_distance from the command center
    and, if possible, BUILDING_DISTANCE from every building. If no random try is far
    enough from buildings, the farthest one found is used; None only without a center.
    """
    buildings = [(building.x, building.y) for _, _, building in world.buildings.occupied()]
    storages = [
        (building.x, building.y)
        for _, _, building in world.buildings.occupied()
        if building.is_storage
    ]
    if not storages:
        return None
    best: Cell | None = None
    best_distance = -1.0
    for _ in range(Director.SPAWN_ATTEMPTS):
        cell = (rng.randrange(world.cols), rng.randrange(world.rows))
        if not _free(world, cell):
            continue
        if not min_distance <= _nearest(cell, storages) <= max_distance:
            continue
        distance = _nearest(cell, buildings)
        if distance >= Director.BUILDING_DISTANCE:
            return cell
        if distance > best_distance:
            best, best_distance = cell, distance
    return best


def _free(world: World, cell: Cell) -> bool:
    x, y = cell
    return (
        passable(world, x, y)
        and world.buildings[x, y] is None
        and world.corrosion.core_at(x, y) is None
    )


def _nearest(cell: Cell, others: list[Cell]) -> float:
    return min((math.dist(cell, other) for other in others), default=math.inf)
