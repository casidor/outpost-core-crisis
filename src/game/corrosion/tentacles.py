import math

from src.balance import Corrosion
from src.game.corrosion.pathing import NEIGHBORS, passable


class TentacleMover:
    def __init__(self, world, planner, shields):
        self.world = world
        self.planner = planner
        self.shields = shields

    def advance(self, tentacles, step):
        for tentacle in tentacles:
            if tentacle.regrow_timer > 0:
                tentacle.regrow_timer -= step
                continue
            tentacle.step_timer += step * tentacle.core.power
            while tentacle.step_timer >= Corrosion.TENTACLE_STEP:
                tentacle.step_timer -= Corrosion.TENTACLE_STEP
                if not self._step(tentacle):
                    tentacle.step_timer = 0.0
                    break

    def _step(self, tentacle):
        distances = self.planner.distances(tentacle.target)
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
        shield = self.shields.crossing((x, y), (head_x, head_y))
        if shield is not None:
            shield.absorb(Corrosion.SHIELD_HIT_DAMAGE)
            return False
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
            if not passable(self.world, cell_x, cell_y):
                return
            if self.shields.crossing((x, y), (cell_x, cell_y)) is not None:
                return
            self._infect(tentacle, cell_x, cell_y)

    def _infect(self, tentacle, x, y):
        self.world.corrosion.infect(x, y)
        tentacle.cells.add((x, y))
