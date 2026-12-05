"""Shared helpers for player command managers."""

from src.game.state import GameState
from src.world.buildings import Building

Result = tuple[bool, str]
"""(ok, reason): reason is a player-facing message when ok is False."""
OK: Result = (True, "")


class CommandManager:
    """Base for player commands that validate input before changing the state."""

    def __init__(self, state: GameState) -> None:
        self.state = state

    def _check_cell(self, x: int, y: int) -> Result:
        if not self.state.playing:
            return False, "Гру завершено"
        if not self.state.world.in_bounds(x, y):
            return False, "Поза полем"
        return OK

    def _building_at(self, x: int, y: int) -> tuple[Building | None, str]:
        ok, reason = self._check_cell(x, y)
        if not ok:
            return None, reason
        building = self.state.world.buildings.get(x, y)
        if building is None:
            return None, "Тут нічого немає"
        return building, ""
