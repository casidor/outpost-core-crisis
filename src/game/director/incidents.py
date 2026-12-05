from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from src.game.director.placement import find_core_cell
from src.world.corrosion import CorrosionCore

if TYPE_CHECKING:
    from src.game.director.director import Director
    from src.game.state import GameState


class Incident(ABC):
    weight: float = 1.0

    @abstractmethod
    def can_run(self, director: Director, state: GameState) -> bool: ...

    @abstractmethod
    def run(self, director: Director, state: GameState) -> bool: ...


class NewCore(Incident):
    def can_run(self, director: Director, state: GameState) -> bool:
        return len(state.world.corrosion.cores) < director.max_cores(state)

    def run(self, director: Director, state: GameState) -> bool:
        cell = find_core_cell(state.world, director.rng)
        if cell is None:
            return False
        director.warn(state, cell, director.core_power(state))
        return True


class EmpowerCore(Incident):
    def can_run(self, director: Director, state: GameState) -> bool:
        cores = state.world.corrosion.cores
        return bool(cores) and len(cores) >= director.max_cores(state)

    def run(self, director: Director, state: GameState) -> bool:
        core = min(state.world.corrosion.cores, key=_strength)
        if not director.corrosion.empower(core):
            return False
        state.emit("core_empowered", core)
        director.rest(state)
        return True


def _strength(core: CorrosionCore) -> tuple[float, float]:
    return core.power, core.hp


INCIDENTS: tuple[Incident, ...] = (NewCore(), EmpowerCore())
