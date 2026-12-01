import os

SAVE_DIR = "saves"
SAVE_EXTENSION = ".json"
MANUAL_SAVE = "save"
AUTOSAVE_PREFIX = "autosave_"
AUTOSAVE_COUNT = 3


def save_path(name: str) -> str:
    os.makedirs(SAVE_DIR, exist_ok=True)
    return os.path.join(SAVE_DIR, name + SAVE_EXTENSION)


def manual_save_path() -> str:
    return save_path(MANUAL_SAVE)


def next_autosave_path() -> str:
    paths = [save_path(f"{AUTOSAVE_PREFIX}{index}") for index in range(1, AUTOSAVE_COUNT + 1)]
    for path in paths:
        if not os.path.exists(path):
            return path
    return min(paths, key=os.path.getmtime)


def latest_save() -> str | None:
    if not os.path.isdir(SAVE_DIR):
        return None
    paths = [
        os.path.join(SAVE_DIR, name)
        for name in os.listdir(SAVE_DIR)
        if name.endswith(SAVE_EXTENSION)
    ]
    return max(paths, key=os.path.getmtime, default=None)
