"""Save slots: manual slots, rotating autosaves and their metadata."""

import json
import os
from dataclasses import dataclass
from datetime import datetime

SAVE_DIR = "saves"
SAVE_EXTENSION = ".json"
SLOT_PREFIX = "slot_"
MANUAL_SLOTS = 3
AUTOSAVE_PREFIX = "autosave_"
AUTOSAVE_COUNT = 3


@dataclass(frozen=True)
class SaveInfo:
    """What the save menu shows about one slot file."""

    path: str
    exists: bool
    readable: bool = False
    saved_at: datetime | None = None
    elapsed: float = 0.0
    status: str = ""


def save_path(name: str) -> str:
    return os.path.join(SAVE_DIR, name + SAVE_EXTENSION)


def slot_path(index: int) -> str:
    return save_path(f"{SLOT_PREFIX}{index}")


def _autosave_paths() -> list[str]:
    return [save_path(f"{AUTOSAVE_PREFIX}{index}") for index in range(1, AUTOSAVE_COUNT + 1)]


def _slot_paths() -> list[str]:
    return [slot_path(index) for index in range(1, MANUAL_SLOTS + 1)]


def next_autosave_path() -> str:
    """First free autosave file, otherwise the oldest one (rotation)."""
    paths = _autosave_paths()
    for path in paths:
        if not os.path.exists(path):
            return path
    return min(paths, key=os.path.getmtime)


def read_info(path: str) -> SaveInfo:
    """Read slot details without loading the game; broken files are marked unreadable."""
    if not os.path.exists(path):
        return SaveInfo(path, exists=False)
    saved_at = datetime.fromtimestamp(os.path.getmtime(path))
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        return SaveInfo(path, True, True, saved_at, float(data["elapsed"]), str(data["status"]))
    except (OSError, KeyError, TypeError, ValueError):
        return SaveInfo(path, True, saved_at=saved_at)


def manual_slots() -> list[SaveInfo]:
    return [read_info(path) for path in _slot_paths()]


def autosaves() -> list[SaveInfo]:
    infos = [read_info(path) for path in _autosave_paths() if os.path.exists(path)]
    return sorted(infos, key=lambda info: info.saved_at or datetime.min, reverse=True)


def delete_save(path: str) -> None:
    if os.path.exists(path):
        os.remove(path)


def latest_save() -> str | None:
    """Path of the newest readable save, manual or auto, for "Continue"."""
    infos = [read_info(path) for path in _slot_paths() + _autosave_paths()]
    readable = [info for info in infos if info.readable and info.saved_at is not None]
    latest = max(readable, key=lambda info: info.saved_at or datetime.min, default=None)
    return None if latest is None else latest.path
