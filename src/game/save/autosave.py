"""Autosave by game time."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.game.save.files import save_game
from src.game.save.slots import next_autosave_path

if TYPE_CHECKING:
    from src.game.game import Game

AUTOSAVE_INTERVAL = 120.0


class Autosaver:
    """Saves every AUTOSAVE_INTERVAL seconds of game time into rotating files."""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.next_at = game.state.elapsed + AUTOSAVE_INTERVAL

    def update(self) -> bool:
        if self.game.state.elapsed < self.next_at:
            return False
        return self.save_now()

    def save_now(self) -> bool:
        state = self.game.state
        if not state.playing:
            return False
        save_game(self.game, next_autosave_path())
        self.next_at = state.elapsed + AUTOSAVE_INTERVAL
        return True
