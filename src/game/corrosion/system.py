"""Corrosion system: everything the corrosion does on its own every tick."""

from __future__ import annotations

import math
from collections.abc import Iterator
from random import Random
from typing import TYPE_CHECKING

from src.balance import Corrosion, Director, Endgame
from src.game.corrosion.decay import CorrosionDecay
from src.game.corrosion.pathing import PathPlanner
from src.game.corrosion.shields import ShieldField
from src.game.corrosion.tentacles import TentacleMover
from src.game.systems import System
from src.world.corrosion import CorrosionCore, Tentacle, damage_rate

if TYPE_CHECKING:
    from src.game.state import GameState
    from src.world.world import World


class CorrosionSystem(System):
    """The corrosion itself: cores, tentacles, growth, shields and damage.

    It never decides when cores appear; the director does that through spawn_core()
    and empower(). Each tick: remove dead cores, replan and move tentacles, grow
    infection, press on shields, wither cut parts and damage buildings.
    """

    def __init__(self, world: World, rng: Random) -> None:
        self.world = world
        self.shields = ShieldField(world)
        self.planner = PathPlanner(world, rng, self.shields)
        self.mover = TentacleMover(world, self.planner, self.shields)
        self.decay = CorrosionDecay(world)

    def update(self, state: GameState, delta_time: float) -> None:
        self._follow_stage(state)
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

    def _follow_stage(self, state: GameState) -> None:
        """Final stages: faster tentacles from stage 2 and more heads on the main target."""
        stage = state.director.stage if state.director.final else 0
        self.mover.speed = Endgame.TENTACLE_SPEEDUP if stage >= 2 else 1.0
        if stage >= Endgame.STAGES:
            share = Endgame.LAST_STAGE_SHARE
        elif stage:
            share = Endgame.FOCUS_SHARE
        else:
            share = Corrosion.FOCUS_SHARE
        if share != self.planner.share:
            self.planner.share = share
            self.planner.invalidate()

    def spawn_core(self, x: int, y: int, power: float) -> CorrosionCore:
        """Create a core with one tentacle at (x, y)."""
        core = CorrosionCore(x, y, power)
        core.tentacles.append(Tentacle(core))
        self.world.corrosion.add_core(core)
        self.planner.invalidate()
        return core

    def empower(self, core: CorrosionCore) -> bool:
        """Make a core stronger and give it one more tentacle (up to MAX_TENTACLES)."""
        if not core.empower(Director.EMPOWER_POWER, Director.MAX_CORE_POWER):
            return False
        if len(core.tentacles) < Director.MAX_TENTACLES:
            core.tentacles.append(Tentacle(core))
        self.planner.invalidate()
        return True

    def apply_pulse(
        self, x: int, y: int, radius: int, strength: float, core_damage: float
    ) -> list[int]:
        """Weaken corrosion in radius, damage cores inside it and check for cuts.

        Returns the cells lost by each tentacle whose head was cut off.
        """
        corrosion = self.world.corrosion
        for cell_x, cell_y, _ in corrosion.cells_around(x, y, radius):
            if corrosion.core_at(cell_x, cell_y) is None:
                corrosion.weaken(cell_x, cell_y, strength)
        for core in corrosion.cores:
            if math.dist((core.x, core.y), (x, y)) <= radius:
                core.damage(core_damage)
        return self.decay.check_cuts(list(self._tentacles()))

    def _tentacles(self) -> Iterator[Tentacle]:
        for core in self.world.corrosion.cores:
            yield from core.tentacles

    def _press_shields(self, tentacles: list[Tentacle], delta_time: float) -> None:
        """Drain shields where tentacles that target their inside touch the border."""
        attacking: set[tuple[int, int]] = set()
        for tentacle in tentacles:
            if tentacle.target and self.shields.covering(tentacle.target) is not None:
                attacking |= tentacle.cells
        if not attacking:
            return
        for shield in self.shields.shields:
            contacts = sum(1 for cell in self.shields.contacts(shield) if cell in attacking)
            if contacts:
                shield.absorb(Corrosion.SHIELD_CONTACT_RATE * contacts * delta_time)

    def _grow(self, step: float) -> None:
        corrosion = self.world.corrosion
        for x, y, _ in corrosion.growing():
            corrosion.grow(x, y, Corrosion.GROWTH_RATE * step)

    def _damage(self, state: GameState, delta_time: float) -> None:
        """Damage buildings on infected cells; heads hit hard, the trail erodes slowly."""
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
