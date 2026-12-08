"""Tentacle movement: one cell per TENTACLE_STEP, never through an active dome."""

from collections.abc import Callable

from src.balance import Corrosion
from src.game.corrosion import CorrosionSystem
from src.game.state import GameState
from src.world.buildings import Building, Shield

Place = Callable[[str, int, int], Building]


def test_tentacle_steps_one_cell_toward_target(
    state: GameState, corrosion: CorrosionSystem, place: Place
) -> None:
    """The head waits for TENTACLE_STEP, then moves one cell and infects it."""
    core = corrosion.spawn_core(0, 0, power=1.0)
    place("node", 7, 7)
    tentacle = core.tentacles[0]

    corrosion.update(state, Corrosion.TENTACLE_STEP - 0.5)
    assert tentacle.head == (0, 0)

    corrosion.update(state, 0.5)
    assert tentacle.head in {(1, 0), (0, 1)}
    assert state.world.corrosion.infected(*tentacle.head)


def test_shield_stops_tentacle(
    state: GameState, corrosion: CorrosionSystem, place: Place
) -> None:
    """Nothing under an active shield gets infected, and the pressure drains it."""
    corrosion.spawn_core(0, 0, power=1.0)
    shield = place("shield", 6, 6)
    assert isinstance(shield, Shield)
    shield.broken = False
    shield.charge = shield.capacity
    radius = shield.spec.radius
    under_dome = {
        (x, y) for x, y, _ in state.world.buildings.cells_around(6, 6, radius)
    }

    for _ in range(10):
        corrosion.update(state, Corrosion.TENTACLE_STEP)

    infected = state.world.corrosion.infected_cells()
    assert infected
    assert not infected & under_dome
    assert shield.charge < shield.capacity
