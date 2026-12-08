"""Where buildings may be placed: every reason can_build refuses, and the happy path."""

from collections.abc import Callable

import pytest

from src.game.building_manager import BuildingManager
from src.game.commands import OK, Result
from src.game.state import GameState
from src.world.buildings import Building
from src.world.terrain import SYMBOL_TILES

Place = Callable[[str, int, int], Building]


@pytest.fixture
def manager(state: GameState, place: Place) -> BuildingManager:
    """Commands on a field: rock at (1, 1), node at (2, 2), corrosion at (3, 3)."""
    state.world.terrain.set(1, 1, SYMBOL_TILES["#"])
    place("node", 2, 2)
    state.world.corrosion.infect(3, 3)
    return BuildingManager(state)


@pytest.mark.parametrize(
    "kind, x, y, expected",
    [
        ("node", 1, 1, (False, "Тут не можна будувати")),
        ("node", 2, 2, (False, "Клітинка зайнята")),
        ("node", 3, 3, (False, "Клітинка заражена")),
        ("drill_1", 4, 4, (False, "Потрібне родовище")),
        ("smelter", 5, 5, (False, "Не вистачає ресурсів")),
        ("node", 9, 9, (False, "Поза полем")),
        ("node", 6, 6, OK),
    ],
    ids=[
        "rock",
        "occupied",
        "infected",
        "no_deposit",
        "too_expensive",
        "out_of_bounds",
        "ok",
    ],
)
def test_can_build(
    manager: BuildingManager, kind: str, x: int, y: int, expected: Result
) -> None:
    """Rock is a wall, a cell holds one building, and the price must be affordable."""
    assert manager.can_build(kind, x, y) == expected
