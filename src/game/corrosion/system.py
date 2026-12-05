import math

from src.balance import Corrosion, Director
from src.game.corrosion.decay import CorrosionDecay
from src.game.corrosion.pathing import PathPlanner
from src.game.corrosion.shields import ShieldField
from src.game.corrosion.tentacles import TentacleMover
from src.game.systems import System
from src.world.corrosion import CorrosionCore, Tentacle, damage_rate


class CorrosionSystem(System):
    def __init__(self, world, rng):
        self.world = world
        self.shields = ShieldField(world)
        self.planner = PathPlanner(world, rng, self.shields)
        self.mover = TentacleMover(world, self.planner, self.shields)
        self.decay = CorrosionDecay(world)

    def update(self, state, delta_time):
        self.decay.reap(state)
        if self.shields.update():
            self.planner.invalidate()
        if self.world.corrosion.cores:
            tentacles = list(self._tentacles())
            self.planner.update(tentacles, delta_time)
            self.mover.advance(tentacles, delta_time)
            self._grow(delta_time)
        self._press_shields(list(self._tentacles()), delta_time)
        self.decay.update(delta_time)
        self._damage(state, delta_time)

    def spawn_core(self, x: int, y: int, power: float) -> CorrosionCore:
        core = CorrosionCore(x, y, power)
        core.tentacles.append(Tentacle(core))
        self.world.corrosion.add_core(core)
        self.planner.invalidate()
        return core

    def empower(self, core: CorrosionCore) -> bool:
        if not core.empower(Director.EMPOWER_POWER, Director.MAX_CORE_POWER):
            return False
        if len(core.tentacles) < Director.MAX_TENTACLES:
            core.tentacles.append(Tentacle(core))
        self.planner.invalidate()
        return True

    def apply_pulse(self, x, y, radius, strength, core_damage):
        corrosion = self.world.corrosion
        for cell_x, cell_y, _ in corrosion.cells_around(x, y, radius):
            if corrosion.core_at(cell_x, cell_y) is None:
                corrosion.weaken(cell_x, cell_y, strength)
        for core in corrosion.cores:
            if math.dist((core.x, core.y), (x, y)) <= radius:
                core.damage(core_damage)
        self.decay.check_cuts(list(self._tentacles()))

    def _tentacles(self):
        for core in self.world.corrosion.cores:
            yield from core.tentacles

    def _press_shields(self, tentacles, delta_time):
        attacking = set()
        for tentacle in tentacles:
            if tentacle.target and self.shields.covering(tentacle.target) is not None:
                attacking |= tentacle.cells
        if not attacking:
            return
        for shield in self.shields.shields:
            contacts = sum(1 for cell in self.shields.contacts(shield) if cell in attacking)
            if contacts:
                shield.absorb(Corrosion.SHIELD_CONTACT_RATE * contacts * delta_time)

    def _grow(self, step):
        corrosion = self.world.corrosion
        for x, y, _ in corrosion.growing():
            corrosion.grow(x, y, Corrosion.GROWTH_RATE * step)

    def _damage(self, state, delta_time):
        buildings = self.world.buildings
        heads = self.world.corrosion.head_cells()
        for x, y, intensity in self.world.corrosion:
            building = buildings[x, y]
            if building is None or building.ruined:
                continue
            rate = damage_rate(intensity, (x, y) in heads)
            if building.damage(rate * delta_time):
                buildings.notify(x, y)
                state.emit("building_ruined", building)
