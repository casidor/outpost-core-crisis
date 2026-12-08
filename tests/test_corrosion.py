"""Corrosion against buildings: how hard it hits and what is left afterwards."""

from collections.abc import Callable
from typing import Any

import pytest

from src.balance import Corrosion
from src.game.corrosion import CorrosionSystem
from src.game.state import GameState, Status
from src.game.systems import OutcomeSystem
from src.world.buildings import Building

Place = Callable[[str, int, int], Building]

TICK = 1.0


def test_head_hits_harder_than_trail(
    state: GameState, corrosion: CorrosionSystem, place: Place
) -> None:
    """A building under a tentacle head loses HEAD_DAMAGE, one on the trail far less.

    One TICK is shorter than TENTACLE_STEP, so the head stays where it was put.
    The trail cell grows by GROWTH_RATE before damage is dealt in the same tick.
    """
    core = corrosion.spawn_core(0, 0, power=1.0)
    head_target = place("node", 3, 3)
    trail_target = place("node", 6, 6)
    core.tentacles[0].head = (3, 3)
    state.world.corrosion.set(3, 3, 1.0)
    state.world.corrosion.set(6, 6, 0.5)

    corrosion.update(state, TICK)

    head_loss = head_target.max_hp - head_target.hp
    trail_loss = trail_target.max_hp - trail_target.hp
    trail_intensity = 0.5 + Corrosion.GROWTH_RATE * TICK
    assert head_loss == pytest.approx(Corrosion.HEAD_DAMAGE * TICK)
    assert trail_loss == pytest.approx(Corrosion.TRAIL_DAMAGE * trail_intensity * TICK)
    assert head_loss > trail_loss


def test_ruined_command_center_loses_game(
    state: GameState, corrosion: CorrosionSystem, place: Place
) -> None:
    """Corrosion finishes off the command center: it stays as a ruin and the match is lost."""
    ruined: list[Building] = []

    def on_event(event: str, *args: Any) -> None:
        if event == "building_ruined":
            ruined.extend(args)

    state.subscribe(on_event)
    outcome = OutcomeSystem()
    core = corrosion.spawn_core(0, 0, power=1.0)
    center = place("command_center", 3, 3)
    center.hp = 5.0
    core.tentacles[0].head = (3, 3)
    state.world.corrosion.set(3, 3, 1.0)

    outcome.update(state, TICK)
    assert state.status is Status.PLAYING

    corrosion.update(state, TICK)
    corrosion.update(state, TICK)
    outcome.update(state, TICK)

    assert center.ruined
    assert state.world.buildings[3, 3] is center
    assert ruined == [center]
    assert state.status is Status.LOST
