import heapq
import math
from collections import deque

from src.balance import Corrosion
from src.game.corrosion.noise import smooth_noise
from src.world.terrain import is_passable

PATH_REFRESH = 5.0
PATH_MIN_INTERVAL = 1.0
MAP_BUILD_INTERVAL = 0.2
NOISE_SCALE = 8
NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def passable(world, x, y):
    return (x, y) in world.terrain and is_passable(world.terrain[x, y])


class PathPlanner:
    def __init__(self, world, rng, shields):
        self.world = world
        self.shields = shields
        self._maps = {}
        self._heat_revision = None
        self._refresh_left = 0.0
        self._cooldown = 0.0
        self._forced = True
        self._pending = deque()
        self._build_left = 0.0
        self._noise = smooth_noise(world.cols, world.rows, rng, NOISE_SCALE)
        self._grids = None

    def invalidate(self):
        self._forced = True

    def distances(self, target):
        return self._maps.get(target)

    def update(self, tentacles, delta_time):
        self._refresh_left -= delta_time
        self._cooldown -= delta_time
        revision = self.world.heat.revision
        heat_changed = revision != self._heat_revision and self._cooldown <= 0
        if self._forced or heat_changed or self._refresh_left <= 0:
            self._replan(tentacles, revision)
        self._build_left -= delta_time
        if self._build_left <= 0:
            self._build_next(tentacles)

    def _replan(self, tentacles, revision):
        self._forced = False
        self._heat_revision = revision
        self._refresh_left = PATH_REFRESH
        self._cooldown = PATH_MIN_INTERVAL
        targets = []
        taken: dict[int, list[tuple[int, int]]] = {}
        for tentacle in tentacles:
            siblings = taken.setdefault(id(tentacle.core), [])
            tentacle.target = self._choose_target(tentacle.head, siblings)
            if tentacle.target is None:
                continue
            siblings.append(tentacle.target)
            if tentacle.target not in targets:
                targets.append(tentacle.target)
        self._maps = {target: self._maps[target] for target in targets if target in self._maps}
        self._pending = deque(targets)

    def _build_next(self, tentacles):
        if not self._pending:
            return
        self._build_left = MAP_BUILD_INTERVAL
        target = self._pending.popleft()
        goals = set()
        for tentacle in tentacles:
            if tentacle.target == target:
                goals.add(tentacle.head)
                goals.add((tentacle.core.x, tentacle.core.y))
        self._maps[target] = self._build_path_map(target, goals)

    def _choose_target(self, head, taken):
        heat = self.world.heat
        scored = [
            (self._score(heat[x, y], (x, y)), (x, y))
            for x, y, building in self.world.buildings
            if not building.ruined
        ]
        if not scored:
            return None
        island = [
            item
            for item in scored
            if all(math.dist(item[1], other) > Corrosion.ISLAND_RADIUS for other in taken)
        ]
        untaken = [item for item in scored if item[1] not in taken]
        scored = island or untaken or scored
        hottest = max(value for value, _ in scored)
        threshold = hottest * (1 - Corrosion.TARGET_TOLERANCE)
        candidates = [cell for value, cell in scored if value >= threshold]
        return min(candidates, key=lambda cell: math.dist(head, cell))

    def _score(self, heat, cell):
        if self.shields.covering(cell) is not None:
            return heat * Corrosion.SHIELDED_TARGET_FACTOR
        return heat

    def _build_path_map(self, start, goals):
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
                if candidate < distances.get(cell, math.inf):
                    distances[cell] = candidate
                    heapq.heappush(queue, (candidate, cell))
        return distances

    def _static_grids(self):
        if self._grids is None:
            world = self.world
            open_cells = []
            base_cost = []
            infected_cost = []
            for y in range(world.rows):
                open_row, base_row, infected_row = [], [], []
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
