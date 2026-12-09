"""Virus director: phases, pressure and incident choice."""

from __future__ import annotations

from random import Random
from typing import TYPE_CHECKING

from src.balance import Corrosion, Endgame
from src.balance import Director as Balance
from src.game.director.incidents import INCIDENTS
from src.game.director.placement import find_core_cell
from src.game.director.state import DirectorPhase
from src.game.state import MAX_THREAT, GameState
from src.game.systems.base import System
from src.world.buildings import Megastructure

if TYPE_CHECKING:
    from src.game.corrosion import CorrosionSystem
    from src.world.world import World


class Director(System):
    """Global virus AI that decides when and what the corrosion does.

    Cycles through buildup (threat meter grows with base heat), warning (a new core
    is announced) and calm (a pause that is longer when the player is under pressure).
    When the meter is full it picks an incident by weight. Once the megastructure
    starts charging the final begins: the meter stops and every charging stage is
    answered with an attack instead. The corrosion only executes its commands:
    spawn_core() and empower().
    """

    def __init__(self, state: GameState, corrosion: CorrosionSystem) -> None:
        self.corrosion = corrosion
        self.rng = Random(state.world.seed + 1)
        self._state = state
        state.subscribe(self._on_event)

    def update(self, state: GameState, delta_time: float) -> None:
        memory = state.director
        memory.pressure = self.pressure(state)
        self._follow_megastructure(state)
        if memory.phase is DirectorPhase.CALM:
            state.threat_rate = 0.0
            memory.timer -= delta_time
            if memory.timer <= 0:
                memory.phase = DirectorPhase.BUILDUP
        elif memory.phase is DirectorPhase.WARNING:
            state.threat_rate = 0.0
            memory.timer -= delta_time
            if memory.timer <= 0:
                self._spawn(state)
        elif memory.final:
            state.threat_rate = 0.0
        else:
            self._build_up(state, delta_time)

    def pressure(self, state: GameState) -> float:
        """How hard the player is pressed, 0..1: mean of living cores / limit,
        ruins in the last RUIN_WINDOW (saturating) and lost command center HP.
        """
        world = state.world
        cores = len(world.corrosion.cores) / max(1, self.max_cores(state))
        window = Balance.RUIN_WINDOW
        recent = [time for time in state.director.ruins if state.elapsed - time <= window]
        state.director.ruins = recent
        ruins = len(recent) / Balance.RUIN_SATURATION
        center = 0.0
        for _, _, building in world.buildings.occupied():
            if building.vital:
                center = 1 - building.hp / building.max_hp
                break
        return min(1.0, (cores + min(1.0, ruins) + center) / 3)

    def max_cores(self, state: GameState) -> int:
        extra = Endgame.EXTRA_CORES if state.director.stage >= Endgame.STAGES else 0
        return state.world.config.max_cores + extra

    def core_power(self, state: GameState) -> float:
        """Strength of a new core, from total base heat."""
        power = state.world.heat.total / Corrosion.POWER_HEAT
        return max(Corrosion.MIN_POWER, min(Corrosion.MAX_POWER, power))

    def warn(self, state: GameState, cell: tuple[int, int], power: float) -> None:
        """Announce a core at cell; it spawns after WARNING_TIME (shorter in the final)."""
        memory = state.director
        memory.phase = DirectorPhase.WARNING
        memory.timer = Endgame.WARNING_TIME if memory.final else Balance.WARNING_TIME
        memory.pending = cell
        memory.pending_power = power
        state.emit("core_incoming", *cell)

    def rest(self, state: GameState) -> None:
        """Start a calm pause scaled by pressure, capped at MAX_PAUSE_FACTOR."""
        memory = state.director
        factor = min(Balance.MAX_PAUSE_FACTOR, 1 + memory.pressure)
        memory.phase = DirectorPhase.CALM
        memory.timer = Balance.BASE_PAUSE * factor

    def _follow_megastructure(self, state: GameState) -> None:
        """Start the final once the megastructure charges; answer each new stage once."""
        mega = find_megastructure(state.world)
        memory = state.director
        if mega is None or mega.ruined:
            return
        if not memory.final:
            if mega.charge <= 0:
                return
            memory.final = True
            state.threat = 0.0
            state.emit("final_started")
        if memory.phase is DirectorPhase.WARNING or mega.stage <= memory.stage:
            return
        memory.stage += 1
        state.emit("final_stage", memory.stage)
        self._stage_attack(state, memory.stage)

    def _stage_attack(self, state: GameState, stage: int) -> None:
        """Stages 1-2: the usual incident; last stage: empower every core, one more near."""
        if stage < Endgame.STAGES:
            self._decide(state)
            return
        for core in list(state.world.corrosion.cores):
            if self.corrosion.empower(core):
                state.emit("core_empowered", core)
        if len(state.world.corrosion.cores) < self.max_cores(state):
            cell = find_core_cell(
                state.world,
                self.rng,
                Endgame.NEAR_SPAWN_DISTANCE,
                Endgame.NEAR_SPAWN_MAX_DISTANCE,
            )
            if cell is not None:
                self.warn(state, cell, self.core_power(state))

    def _build_up(self, state: GameState, delta_time: float) -> None:
        world = state.world
        mercy = 1 - Balance.MERCY * state.director.pressure
        state.threat_rate = world.heat.total * Corrosion.THREAT_RATE * world.config.threat * mercy
        state.threat = min(MAX_THREAT, state.threat + state.threat_rate * delta_time)
        if state.threat >= MAX_THREAT:
            self._decide(state)

    def _decide(self, state: GameState) -> None:
        available = [incident for incident in INCIDENTS if incident.can_run(self, state)]
        while available:
            weights = [incident.weight for incident in available]
            incident = self.rng.choices(available, weights)[0]
            if incident.run(self, state):
                state.threat = 0.0
                return
            available.remove(incident)

    def _spawn(self, state: GameState) -> None:
        memory = state.director
        cell = memory.pending
        memory.pending = None
        if cell is None:
            memory.phase = DirectorPhase.BUILDUP
            return
        x, y = cell
        self.corrosion.spawn_core(x, y, memory.pending_power)
        corrosion = state.world.corrosion
        event = "corrosion_returned" if corrosion.started else "corrosion_started"
        corrosion.started = True
        state.emit(event, x, y)
        self.rest(state)

    def _on_event(self, event: str, *args: object) -> None:
        if event == "building_ruined":
            building = args[0]
            self._state.director.ruins.append(self._state.elapsed)
            if isinstance(building, Megastructure):
                building.reset_to_stage_start()
                self._state.emit("megastructure_fell", building.stage)


def find_megastructure(world: World) -> Megastructure | None:
    """The megastructure on the field, ruined or not; None before it is built."""
    for _, _, building in world.buildings.occupied():
        if isinstance(building, Megastructure):
            return building
    return None
