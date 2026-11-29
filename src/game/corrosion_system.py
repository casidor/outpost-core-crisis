import heapq
import math

from src.balance import Corrosion
from src.game.state import MAX_THREAT
from src.game.systems import System
from src.world.corrosion import CorrosionCore, Tentacle
from src.world.terrain import is_passable

SPAWN_ATTEMPTS = 200
PATH_REFRESH = 5.0
NOISE_SCALE = 8
NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))


class CorrosionSystem(System):
    def __init__(self, world, builder, rng):
        self.world = world
        self.builder = builder
        self._rng = rng
        self._maps = {}
        self._heat_revision = None
        self._refresh_left = 0.0
        self._noise = smooth_noise(world.cols, world.rows, rng, NOISE_SCALE)

    def update(self, state, delta_time):
        self._try_start(state, delta_time)
        if not self.world.corrosion.cores:
            return
        aggression = Corrosion.BASE_AGGRESSION + state.threat / MAX_THREAT
        self._update_targets(delta_time)
        self._advance(aggression * delta_time)
        self._grow(aggression * delta_time)
        self._damage(state, delta_time)

    def spawn_core(self, x, y):
        core = CorrosionCore(x, y)
        core.tentacles.append(Tentacle(core))
        self.world.corrosion.add_core(core)
        self._heat_revision = None
        return core

    def apply_pulse(self, x, y, radius, strength, core_damage):
        corrosion = self.world.corrosion
        for cell_x, cell_y, _ in corrosion.cells_around(x, y, radius):
            if corrosion.core_at(cell_x, cell_y) is None:
                corrosion.weaken(cell_x, cell_y, strength)
        for core in corrosion.cores:
            if math.dist((core.x, core.y), (x, y)) <= radius:
                core.damage(core_damage)

    def _try_start(self, state, delta_time):
        if self.world.corrosion.cores:
            return
        if not state.corrosion_started:
            if state.threat < Corrosion.START_THREAT:
                return
        else:
            state.corrosion_return_timer -= delta_time
            if state.corrosion_return_timer > 0:
                return
        cell = self._spawn_cell()
        if cell is None:
            return
        self.spawn_core(*cell)
        event = "corrosion_returned" if state.corrosion_started else "corrosion_started"
        state.corrosion_started = True
        state.corrosion_return_timer = Corrosion.RETURN_DELAY
        state.emit(event, *cell)

    def _spawn_cell(self):
        center = self._command_center()
        if center is None:
            return None
        world = self.world
        for _ in range(SPAWN_ATTEMPTS):
            x = self._rng.randrange(world.cols)
            y = self._rng.randrange(world.rows)
            if math.dist((x, y), (center.x, center.y)) < Corrosion.SPAWN_DISTANCE:
                continue
            if self._passable(x, y) and world.buildings[x, y] is None:
                return x, y
        return None

    def _command_center(self):
        for _, _, building in self.world.buildings:
            if building.is_storage:
                return building
        return None

    def _choose_target(self, head):
        heat = self.world.heat
        scored = [(heat[x, y], (x, y)) for x, y, _ in self.world.buildings]
        if not scored:
            return None
        hottest = max(value for value, _ in scored)
        threshold = hottest * (1 - Corrosion.TARGET_TOLERANCE)
        candidates = [cell for value, cell in scored if value >= threshold]
        return min(candidates, key=lambda cell: math.dist(head, cell))

    def _tentacles(self):
        for core in self.world.corrosion.cores:
            yield from core.tentacles

    def _update_targets(self, delta_time):
        self._refresh_left -= delta_time
        revision = self.world.heat.revision
        if revision == self._heat_revision and self._refresh_left > 0:
            return
        self._heat_revision = revision
        self._refresh_left = PATH_REFRESH
        self._maps = {}
        for tentacle in self._tentacles():
            target = self._choose_target(tentacle.head)
            tentacle.target = target
            if target is not None and target not in self._maps:
                self._maps[target] = self._build_path_map(target)

    def _build_path_map(self, start):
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
        noise = Corrosion.PATH_NOISE * self._noise[y][x]
        if self.world.corrosion.infected(x, y):
            return Corrosion.INFECTED_COST + noise
        if self.world.deposits[x, y] is not None:
            return Corrosion.DEPOSIT_COST + noise
        return Corrosion.GROUND_COST + noise

    def _advance(self, step):
        for tentacle in self._tentacles():
            tentacle.step_timer += step
            while tentacle.step_timer >= Corrosion.TENTACLE_STEP:
                tentacle.step_timer -= Corrosion.TENTACLE_STEP
                if not self._step(tentacle):
                    tentacle.step_timer = 0.0
                    break

    def _step(self, tentacle):
        distances = self._maps.get(tentacle.target)
        if distances is None:
            return False
        x, y = tentacle.head
        here = distances.get((x, y), math.inf)
        closest = here
        direction = None
        for dx, dy in NEIGHBORS:
            distance = distances.get((x + dx, y + dy), math.inf)
            if distance < closest:
                closest = distance
                direction = (dx, dy)
        if direction is None:
            return False
        dx, dy = direction
        head_x, head_y = x + dx, y + dy
        tentacle.head = (head_x, head_y)
        tentacle.travelled += here - closest
        self._infect(tentacle, head_x, head_y)
        side = self._side_width(tentacle, closest)
        for side_x, side_y in ((-dy, dx), (dy, -dx)):
            self._widen(tentacle, head_x, head_y, side_x, side_y, side)
        return True

    def _side_width(self, tentacle, remaining):
        total = tentacle.travelled + remaining
        if total <= 0:
            return 0
        left = remaining / total
        return round(Corrosion.TENTACLE_MAX_SIDE * left)

    def _widen(self, tentacle, x, y, side_x, side_y, side):
        for offset in range(1, side + 1):
            cell_x, cell_y = x + side_x * offset, y + side_y * offset
            if not self._passable(cell_x, cell_y):
                return
            self._infect(tentacle, cell_x, cell_y)

    def _infect(self, tentacle, x, y):
        self.world.corrosion.infect(x, y)
        tentacle.cells.add((x, y))

    def _grow(self, step):
        corrosion = self.world.corrosion
        for x, y, _ in corrosion:
            corrosion.grow(x, y, Corrosion.GROWTH_RATE * step)

    def _damage(self, state, delta_time):
        buildings = self.world.buildings
        for x, y, intensity in self.world.corrosion:
            building = buildings[x, y]
            if building is None:
                continue
            if building.damage(Corrosion.DAMAGE_RATE * intensity * delta_time):
                self.builder.destroy(x, y)
                state.emit("building_destroyed", building)
                if not state.playing:
                    return


def smooth_noise(cols, rows, rng, scale):
    grid_cols = cols // scale + 2
    grid_rows = rows // scale + 2
    grid = [[rng.random() for _ in range(grid_cols)] for _ in range(grid_rows)]
    return [
        [_sample(grid, x / scale, y / scale) for x in range(cols)] for y in range(rows)
    ]


def _sample(grid, gx, gy):
    x0, y0 = int(gx), int(gy)
    tx, ty = _smoothstep(gx - x0), _smoothstep(gy - y0)
    top = _lerp(grid[y0][x0], grid[y0][x0 + 1], tx)
    bottom = _lerp(grid[y0 + 1][x0], grid[y0 + 1][x0 + 1], tx)
    return _lerp(top, bottom, ty)


def _smoothstep(t):
    return t * t * (3 - 2 * t)


def _lerp(a, b, t):
    return a + (b - a) * t
