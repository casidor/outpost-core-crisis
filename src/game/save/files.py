"""Reading and writing save files."""

from __future__ import annotations

import json
import os
import re
from typing import TYPE_CHECKING

from src.game.save.serialize import SaveError, state_from_dict, state_to_dict
from src.game.state import GameState

if TYPE_CHECKING:
    from src.game.game import Game

INDENT = 2
FLAT_LIST = re.compile(r"\[[^\[\]{}\"]*\]")


def save_game(game: Game, path: str) -> None:
    """Write the game as JSON through a temp file, so a crash never leaves half a save."""
    text = _to_json(state_to_dict(game.state))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        file.write(text)
    os.replace(temp_path, path)


def load_game(path: str) -> GameState:
    """Read a save file; raises SaveError if its content is broken."""
    with open(path, encoding="utf-8") as file:
        try:
            return state_from_dict(json.load(file))
        except (KeyError, TypeError, ValueError) as error:
            raise SaveError("Файл збереження пошкоджено") from error


def _to_json(data: object) -> str:
    text = json.dumps(data, ensure_ascii=False, indent=INDENT)
    return FLAT_LIST.sub(_flatten, text) + "\n"


def _flatten(match: re.Match[str]) -> str:
    return "[" + " ".join(match.group()[1:-1].split()) + "]"
