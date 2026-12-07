"""Player settings persisted as JSON."""

import json
from dataclasses import asdict, dataclass, fields

SETTINGS_PATH = "settings.json"


@dataclass
class Settings:
    """Player settings stored in settings.json next to the game."""

    music_enabled: bool = True
    music_volume: float = 0.5
    show_fps: bool = False
    telemetry: bool = False
    ui_scale: float = 1.0

    @classmethod
    def load(cls, path: str = SETTINGS_PATH) -> "Settings":
        """Read settings; a missing or broken file gives defaults, unknown keys are ignored."""
        try:
            with open(path, encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            return cls()
        if not isinstance(data, dict):
            return cls()
        known = {field.name for field in fields(cls)}
        return cls(**{key: value for key, value in data.items() if key in known})

    def save(self, path: str = SETTINGS_PATH) -> bool:
        """Write settings; returns False if the file could not be written."""
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(asdict(self), file, indent=2)
        except OSError:
            return False
        return True
