"""Autosave by game time."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from src.game.save.files import save_game
from src.game.save.slots import next_autosave_path

if TYPE_CHECKING:
    from src.game.game import Game

AUTOSAVE_INTERVAL = 120.0


class AutosaveResult(Enum):
    """What an autosave attempt did, so the UI can tell a skip from a failure."""

    SKIPPED = "skipped"
    SAVED = "saved"
    FAILED = "failed"


class Autosaver:
    """Saves every AUTOSAVE_INTERVAL seconds of game time into rotating files."""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.next_at = game.state.elapsed + AUTOSAVE_INTERVAL

    def update(self) -> AutosaveResult:
        if self.game.state.elapsed < self.next_at:
            return AutosaveResult.SKIPPED
        return self.save_now()

    def save_now(self) -> AutosaveResult:
        state = self.game.state
        if not state.playing:
            return AutosaveResult.SKIPPED
        try:
            save_game(self.game, next_autosave_path())
        except OSError:
            return AutosaveResult.FAILED
        finally:
            self.next_at = state.elapsed + AUTOSAVE_INTERVAL
        return AutosaveResult.SAVED
