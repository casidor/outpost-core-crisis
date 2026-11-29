from collections import deque

from src.balance import Corrosion
from src.game.corrosion.pathing import NEIGHBORS


class CorrosionDecay:
    def __init__(self, world):
        self.world = world

    def reap(self, state):
        corrosion = self.world.corrosion
        for core in [core for core in corrosion.cores if core.destroyed]:
            corrosion.remove_core(core)
            for tentacle in core.tentacles:
                self._wither_all(tentacle.cells)
            corrosion.wither(core.x, core.y)
            state.emit("core_destroyed", core)

    def check_cuts(self, tentacles):
        for tentacle in tentacles:
            self._check_cut(tentacle)

    def update(self, delta_time):
        corrosion = self.world.corrosion
        for x, y in corrosion.withering_cells():
            corrosion.weaken(x, y, Corrosion.WITHER_RATE * delta_time)

    def _check_cut(self, tentacle):
        corrosion = self.world.corrosion
        core = (tentacle.core.x, tentacle.core.y)
        alive = {cell for cell in tentacle.cells if corrosion.infected(*cell)}
        connected = self._connected(core, alive)
        self._wither_all(alive - connected)
        tentacle.cells = connected
        if tentacle.head != core and tentacle.head not in connected:
            tentacle.regrow(Corrosion.REGROW_DELAY)

    def _connected(self, start, cells):
        seen = {start}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for dx, dy in NEIGHBORS:
                cell = (x + dx, y + dy)
                if cell in cells and cell not in seen:
                    seen.add(cell)
                    queue.append(cell)
        return seen & cells

    def _wither_all(self, cells):
        corrosion = self.world.corrosion
        for x, y in cells:
            corrosion.wither(x, y)
