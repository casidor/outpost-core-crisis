import heapq
import math

from src.balance import Corrosion
from src.game.corrosion.noise import smooth_noise
from src.world.terrain import is_passable

PATH_REFRESH = 5.0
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
        self._noise = smooth_noise(world.cols, world.rows, rng, NOISE_SCALE)

    def invalidate(self):
        self._heat_revision = None

    def distances(self, target):
        return self._maps.get(target)

    def update(self, tentacles, delta_time):
        self._refresh_left -= delta_time
        revision = self.world.heat.revision
        if revision == self._heat_revision and self._refresh_left > 0:
            return
        self._heat_revision = revision
        self._refresh_left = PATH_REFRESH
        self._maps = {}
        for tentacle in tentacles:
            target = self._choose_target(tentacle.head)
            tentacle.target = target
            if target is not None and target not in self._maps:
                self._maps[target] = self._build_path_map(target)

    def _choose_target(self, head):
        heat = self.world.heat
        scored = [
            (self._score(heat[x, y], (x, y)), (x, y))
            for x, y, building in self.world.buildings
            if not building.ruined
        ]
        if not scored:
            return None
        hottest = max(value for value, _ in scored)
        threshold = hottest * (1 - Corrosion.TARGET_TOLERANCE)
        candidates = [cell for value, cell in scored if value >= threshold]
        return min(candidates, key=lambda cell: math.dist(head, cell))

    def _score(self, heat, cell):
        if self.shields.covering(cell) is not None:
            return heat * Corrosion.SHIELDED_TARGET_FACTOR
        return heat

    def _build_path_map(self, start):
        distances = {start: 0.0}
        queue = [(0.0, start)]
        while queue:
            distance, (x, y) = heapq.heappop(queue)
            if distance > distances[(x, y)]:
                continue
            for dx, dy in NEIGHBORS:
                cell = (x + dx, y + dy)
                if not passable(self.world, *cell):
                    continue
                candidate = distance + self._cost(*cell)
                if self.shields.crossing((x, y), cell) is not None:
                    candidate += Corrosion.SHIELD_COST
                if candidate < distances.get(cell, math.inf):
                    distances[cell] = candidate
                    heapq.heappush(queue, (candidate, cell))
        return distances

    def _cost(self, x, y):
        noise = Corrosion.PATH_NOISE * self._noise[y][x]
        if self.world.corrosion.infected(x, y):
            return Corrosion.INFECTED_COST + noise
        if self.world.deposits[x, y] is not None:
            return Corrosion.DEPOSIT_COST + noise
        return Corrosion.GROUND_COST + noise
