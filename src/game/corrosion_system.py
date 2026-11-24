import heapq
import math

from src.game.state import MAX_THREAT
from src.game.systems import System
from src.world.terrain import is_passable

START_THREAT = 30.0
RETURN_DELAY = 60.0
SPAWN_DISTANCE = 25
SPAWN_ATTEMPTS = 200
BASE_AGGRESSION = 0.5
GROWTH_RATE = 0.05
MATURE_INTENSITY = 0.5
SPREAD_RATE = 0.3
HEAT_ATTRACTION = 1.0
PATH_BONUS = 3.0
DAMAGE_RATE = 5.0
GROUND_COST = 1.0
DEPOSIT_COST = 2.0
INFECTED_COST = 0.5
PATH_REFRESH = 5.0
NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))


class CorrosionSystem(System):
    def __init__(self, world, builder, rng):
        self.world = world
        self.builder = builder
        self._rng = rng
        self._target = None
        self._path = {}
        self._heat_revision = None
        self._path_left = 0.0

    def update(self, state, delta_time):
        self._try_start(state, delta_time)
        if len(self.world.corrosion) == 0:
            return
        aggression = BASE_AGGRESSION + state.threat / MAX_THREAT
        self._update_path(delta_time)
        self._grow(aggression * delta_time)
        self._spread(aggression * delta_time)
        self._damage(state, delta_time)

    def _try_start(self, state, delta_time):
        corrosion = self.world.corrosion
        if len(corrosion) > 0:
            return
        if not state.corrosion_started:
            if state.threat < START_THREAT:
                return
        else:
            state.corrosion_return_timer -= delta_time
            if state.corrosion_return_timer > 0:
                return
        cell = self._spawn_cell()
        if cell is None:
            return
        corrosion.infect(*cell)
        event = "corrosion_returned" if state.corrosion_started else "corrosion_started"
        state.corrosion_started = True
        state.corrosion_return_timer = RETURN_DELAY
        state.emit(event, *cell)

    def _spawn_cell(self):
        center = self._command_center()
        if center is None:
            return None
        world = self.world
        for _ in range(SPAWN_ATTEMPTS):
            x = self._rng.randrange(world.cols)
            y = self._rng.randrange(world.rows)
            if math.dist((x, y), (center.x, center.y)) < SPAWN_DISTANCE:
                continue
            if self._passable(x, y) and world.buildings[x, y] is None:
                return x, y
        return None

    def _command_center(self):
        for _, _, building in self.world.buildings:
            if building.is_storage:
                return building
        return None

    def _hottest_building(self):
        buildings = [building for _, _, building in self.world.buildings]
        return max(buildings, key=lambda building: building.heat, default=None)

    def _update_path(self, delta_time):
        self._path_left -= delta_time
        revision = self.world.heat.revision
        if revision == self._heat_revision and self._path_left > 0:
            return
        self._heat_revision = revision
        self._path_left = PATH_REFRESH
        self._target = self._hottest_building()
        self._path = {} if self._target is None else self._build_path_map(self._target)

    def _build_path_map(self, target):
        start = (target.x, target.y)
        distances = {start: 0.0}
        queue = [(0.0, start)]
        while queue:
            distance, (x, y) = heapq.heappop(queue)
            if distance > distances[(x, y)]:
                continue
            for dx, dy in NEIGHBORS:
                cell = (x + dx, y + dy)
                if not self._passable(*cell):
                    continue
                candidate = distance + self._cost(*cell)
                if candidate < distances.get(cell, math.inf):
                    distances[cell] = candidate
                    heapq.heappush(queue, (candidate, cell))
        return distances

    def _passable(self, x, y):
        return (x, y) in self.world.terrain and is_passable(self.world.terrain[x, y])

    def _cost(self, x, y):
        if self.world.corrosion.infected(x, y):
            return INFECTED_COST
        if self.world.deposits[x, y] is not None:
            return DEPOSIT_COST
        return GROUND_COST

    def _grow(self, step):
        corrosion = self.world.corrosion
        for x, y, _ in corrosion:
            corrosion.grow(x, y, GROWTH_RATE * step)

    def _spread(self, step):
        corrosion = self.world.corrosion
        chance = SPREAD_RATE * step
        for x, y, intensity in corrosion:
            if intensity < MATURE_INTENSITY or self._rng.random() >= chance:
                continue
            cell = self._pick_neighbor(x, y)
            if cell is not None:
                corrosion.infect(*cell)

    def _pick_neighbor(self, x, y):
        corrosion = self.world.corrosion
        candidates = [
            (x + dx, y + dy)
            for dx, dy in NEIGHBORS
            if self._passable(x + dx, y + dy) and not corrosion.infected(x + dx, y + dy)
        ]
        if not candidates:
            return None
        here = self._path.get((x, y), math.inf)
        weights = [self._weight(cell, here) for cell in candidates]
        return self._rng.choices(candidates, weights=weights)[0]

    def _weight(self, cell, here):
        weight = 1.0 + HEAT_ATTRACTION * self.world.heat[cell]
        if self._path.get(cell, math.inf) < here:
            weight += PATH_BONUS
        return weight

    def _damage(self, state, delta_time):
        buildings = self.world.buildings
        for x, y, intensity in self.world.corrosion:
            building = buildings[x, y]
            if building is None:
                continue
            if building.damage(DAMAGE_RATE * intensity * delta_time):
                self.builder.destroy(x, y)
                state.emit("building_destroyed", building)
                if not state.playing:
                    return
