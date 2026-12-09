"""Corrosion pathing: attack slots, head assignment and Dijkstra distance maps."""

from __future__ import annotations

import heapq
import math
from collections import deque
from dataclasses import dataclass
from random import Random
from typing import TYPE_CHECKING

from src.balance import Corrosion
from src.game.corrosion.assignment import assign_greedy
from src.game.corrosion.noise import smooth_noise
from src.world.corrosion import Tentacle
from src.world.layer import Cell
from src.world.terrain import is_passable

if TYPE_CHECKING:
    from src.game.corrosion.shields import ShieldField
    from src.world.world import World

DistanceMap = dict[Cell, float]
Grids = tuple[list[list[bool]], list[list[float]], list[list[float]]]

PATH_REFRESH = 5.0
PATH_MIN_INTERVAL = 1.0
MAP_BUILD_INTERVAL = 0.2
NOISE_SCALE = 8
NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def passable(world: World, x: int, y: int) -> bool:
    """True if corrosion can grow through (x, y): inside the map and not rock."""
    return (x, y) in world.terrain and is_passable(world.terrain[x, y])


@dataclass(frozen=True)
class Slot:
    """A place in the attack: a target building, approached from a sector if angle is set.

    Slots of the main target get evenly spread angles, so heads come from different
    sides instead of one column; other targets get a single slot without a sector.
    """

    target: Cell
    angle: float | None = None
    half_width: float = math.pi

    def point(self) -> tuple[float, float]:
        """Where a head should come from: APPROACH_RADIUS out along the angle."""
        x, y = self.target
        if self.angle is None:
            return float(x), float(y)
        reach = Corrosion.APPROACH_RADIUS
        return x + reach * math.cos(self.angle), y + reach * math.sin(self.angle)

    def off_sector(self, cell: Cell) -> bool:
        """True for cells near the target that lie outside this slot's sector."""
        if self.angle is None:
            return False
        dx, dy = cell[0] - self.target[0], cell[1] - self.target[1]
        if dx == dy == 0 or dx * dx + dy * dy > Corrosion.APPROACH_RADIUS**2:
            return False
        turn = (math.atan2(dy, dx) - self.angle + math.pi) % (2 * math.pi) - math.pi
        return abs(turn) > self.half_width


class PathPlanner:
    """Splits all heads between attack slots and builds a distance map per slot.

    The hottest building is the main target and gets share of the heads as slots
    from different sides; every other head gets one of the next hottest buildings,
    each farther than ISLAND_RADIUS from the ones already chosen (shielded buildings
    count less). Heads are matched to slots greedily: the closest free pair first.
    For each slot a Dijkstra map is built outward from its target, so every head just
    steps to its cheapest neighbor. Maps are rebuilt gradually (one per
    MAP_BUILD_INTERVAL) to avoid frame spikes.
    """

    def __init__(self, world: World, rng: Random, shields: ShieldField) -> None:
        self.world = world
        self.shields = shields
        self._maps: dict[Slot, DistanceMap] = {}
        self._slots: dict[int, Slot] = {}
        self._heat_revision: int | None = None
        self._refresh_left = 0.0
        self._cooldown = 0.0
        self._forced = True
        self._pending: deque[Slot] = deque()
        self._build_left = 0.0
        self._noise = smooth_noise(world.cols, world.rows, rng, NOISE_SCALE)
        self._grids: Grids | None = None
        self.share = Corrosion.FOCUS_SHARE

    def invalidate(self) -> None:
        """Force a replan on the next update (buildings, shields or cores changed)."""
        self._forced = True

    def distances(self, tentacle: Tentacle) -> DistanceMap | None:
        """Distance map toward the tentacle's slot, or None if it is not built yet."""
        slot = self._slots.get(id(tentacle))
        return None if slot is None else self._maps.get(slot)

    def update(self, tentacles: list[Tentacle], delta_time: float) -> None:
        """Replan when heat changes or every PATH_REFRESH seconds; build pending maps."""
        self._refresh_left -= delta_time
        self._cooldown -= delta_time
        revision = self.world.heat.revision
        heat_changed = revision != self._heat_revision and self._cooldown <= 0
        if self._forced or heat_changed or self._refresh_left <= 0:
            self._replan(tentacles, revision)
        self._build_left -= delta_time
        if self._build_left <= 0:
            self._build_next(tentacles)

    def _replan(self, tentacles: list[Tentacle], revision: int) -> None:
        self._forced = False
        self._heat_revision = revision
        self._refresh_left = PATH_REFRESH
        self._cooldown = PATH_MIN_INTERVAL
        slots = self._make_slots(tentacles)
        chosen = assign_greedy(self._costs(tentacles, slots))
        self._slots = {}
        for tentacle, index in zip(tentacles, chosen, strict=True):
            slot = slots[index] if slots else None
            tentacle.target = None if slot is None else slot.target
            if slot is not None:
                self._slots[id(tentacle)] = slot
        used = set(self._slots.values())
        self._maps = {slot: self._maps[slot] for slot in used if slot in self._maps}
        fresh = dict.fromkeys(self._slots.values())
        self._pending = deque(slot for slot in fresh if slot not in self._maps)

    def _make_slots(self, tentacles: list[Tentacle]) -> list[Slot]:
        """One slot per head: share of them on the hottest building, one per next target."""
        count = len(tentacles)
        scored = sorted(
            (
                (self._score(self.world.heat[x, y] or 0.0, (x, y)), (x, y))
                for x, y, building in self.world.buildings
                if not building.ruined
            ),
            reverse=True,
        )
        if not count or not scored:
            return []
        main = scored[0][1]
        others: list[Cell] = []
        wanted = count - max(1, round(count * self.share))
        for _, cell in scored[1:]:
            if len(others) >= wanted:
                break
            if all(math.dist(cell, other) > Corrosion.ISLAND_RADIUS for other in (main, *others)):
                others.append(cell)
        return [*self._main_slots(main, count - len(others), tentacles), *map(Slot, others)]

    def _main_slots(self, main: Cell, count: int, tentacles: list[Tentacle]) -> list[Slot]:
        """count slots around the main target, the first facing where the heads come from.

        Each sector covers SECTOR_SHARE of its share of the circle, leaving gaps between
        neighbours, so two heads do not meet on a shared border.
        """
        if count == 1:
            return [Slot(main)]
        mean_x = sum(t.head[0] for t in tentacles) / len(tentacles)
        mean_y = sum(t.head[1] for t in tentacles) / len(tentacles)
        step = math.pi / 4
        facing = round(math.atan2(mean_y - main[1], mean_x - main[0]) / step) * step
        width = math.pi / count * Corrosion.SECTOR_SHARE
        return [
            Slot(main, (facing + 2 * math.pi * i / count) % (2 * math.pi), width)
            for i in range(count)
        ]

    def _costs(self, tentacles: list[Tentacle], slots: list[Slot]) -> list[list[float]]:
        """Distance from each head to each slot, a bit less for the slot it already has."""
        costs = []
        for tentacle in tentacles:
            current = self._slots.get(id(tentacle))
            row = []
            for slot in slots:
                cost = math.dist(tentacle.head, slot.point())
                if slot == current:
                    cost -= Corrosion.KEEP_BONUS
                row.append(cost)
            costs.append(row)
        return costs

    def _build_next(self, tentacles: list[Tentacle]) -> None:
        if not self._pending:
            return
        self._build_left = MAP_BUILD_INTERVAL
        slot = self._pending.popleft()
        goals: set[Cell] = set()
        for tentacle in tentacles:
            if self._slots.get(id(tentacle)) == slot:
                goals.add(tentacle.head)
                goals.add((tentacle.core.x, tentacle.core.y))
        self._maps[slot] = self._build_path_map(slot, goals)

    def _score(self, heat: float, cell: Cell) -> float:
        if self.shields.covering(cell) is not None:
            return heat * Corrosion.SHIELDED_TARGET_FACTOR
        return heat

    def _build_path_map(self, slot: Slot, goals: set[Cell]) -> DistanceMap:
        """Dijkstra from the slot's target over passable cells until every goal is reached.

        Step cost depends on the cell (ground, deposit or already infected) plus noise;
        crossing a shield border adds SHIELD_COST, so tentacles prefer to go around domes;
        cells near the target outside the slot's sector add SECTOR_COST, so each head
        comes in from its own side.
        """
        start = slot.target
        open_cells, base_cost, infected_cost = self._static_grids()
        cols, rows = self.world.cols, self.world.rows
        infected = self.world.corrosion.infected_cells()
        cover = self.shields.cover
        distances = {start: 0.0}
        queue = [(0.0, start)]
        remaining = set(goals)
        while queue:
            distance, (x, y) = heapq.heappop(queue)
            if distance > distances[(x, y)]:
                continue
            remaining.discard((x, y))
            if not remaining:
                break
            inside = (x, y) in cover
            for dx, dy in NEIGHBORS:
                nx, ny = x + dx, y + dy
                if not (0 <= nx < cols and 0 <= ny < rows and open_cells[ny][nx]):
                    continue
                cell = (nx, ny)
                cost = infected_cost[ny][nx] if cell in infected else base_cost[ny][nx]
                candidate = distance + cost
                if (cell in cover) != inside:
                    candidate += Corrosion.SHIELD_COST
                if slot.off_sector(cell):
                    candidate += Corrosion.SECTOR_COST
                if candidate < distances.get(cell, math.inf):
                    distances[cell] = candidate
                    heapq.heappush(queue, (candidate, cell))
        return distances

    def _static_grids(self) -> Grids:
        """Passability and base step costs per cell, computed once and cached."""
        if self._grids is None:
            world = self.world
            open_cells: list[list[bool]] = []
            base_cost: list[list[float]] = []
            infected_cost: list[list[float]] = []
            for y in range(world.rows):
                open_row: list[bool] = []
                base_row: list[float] = []
                infected_row: list[float] = []
                for x in range(world.cols):
                    noise = Corrosion.PATH_NOISE * self._noise[y][x]
                    ground = (
                        Corrosion.DEPOSIT_COST
                        if world.deposits[x, y] is not None
                        else Corrosion.GROUND_COST
                    )
                    open_row.append(passable(world, x, y))
                    base_row.append(ground + noise)
                    infected_row.append(Corrosion.INFECTED_COST + noise)
                open_cells.append(open_row)
                base_cost.append(base_row)
                infected_cost.append(infected_row)
            self._grids = (open_cells, base_cost, infected_cost)
        return self._grids
