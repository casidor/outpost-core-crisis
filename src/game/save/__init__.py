from __future__ import annotations

import json
import os
import re
from typing import TYPE_CHECKING

from src.game.save.serialize import SaveError, state_from_dict, state_to_dict
from src.game.state import GameState

if TYPE_CHECKING:
    from src.game.game import Game

SAVE_PATH = "save.json"
INDENT = 2
FLAT_LIST = re.compile(r"\[[^\[\]{}\"]*\]")

__all__ = ["SAVE_PATH", "SaveError", "load_game", "save_game"]


def save_game(game: Game, path: str) -> None:
    text = _to_json(state_to_dict(game.state))
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        file.write(text)
    os.replace(temp_path, path)


def load_game(path: str) -> GameState:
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
