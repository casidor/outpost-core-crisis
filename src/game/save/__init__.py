"""Saving and loading games."""

from src.game.save.autosave import Autosaver, AutosaveResult
from src.game.save.files import load_game, save_game
from src.game.save.serialize import CorruptSaveError, SaveError, SaveVersionError
from src.game.save.slots import latest_save

__all__ = [
    "AutosaveResult",
    "Autosaver",
    "CorruptSaveError",
    "SaveError",
    "SaveVersionError",
    "latest_save",
    "load_game",
    "save_game",
]
