"""World creation settings: map type, difficulty and their presets."""

from dataclasses import asdict, dataclass, fields, replace
from typing import Any

from src.balance import Corrosion, Terrain

MAP_TYPES = {
    "canyons": 0.47,
    "mixed": Terrain.ROCK_FILL,
    "wasteland": 0.42,
}

DIFFICULTIES: dict[str, dict[str, Any]] = {
    "easy": {"threat": 0.7, "max_cores": 2, "deposit_amount": 1.3},
    "normal": {"threat": 1.0, "max_cores": Corrosion.MAX_CORES, "deposit_amount": 1.0},
    "hard": {"threat": 1.4, "max_cores": 4, "deposit_amount": 0.8},
}

DEFAULT_MAP_TYPE = "mixed"
DEFAULT_DIFFICULTY = "normal"


@dataclass(frozen=True)
class WorldConfig:
    """Parameters a world is generated with; saved with the game.

    rock_fill is the starting rock chance for cave generation, deposit_count and
    deposit_amount scale the number and size of deposits, threat scales the
    threat meter speed and max_cores limits living corrosion cores.
    """

    map_type: str = DEFAULT_MAP_TYPE
    difficulty: str = DEFAULT_DIFFICULTY
    rock_fill: float = Terrain.ROCK_FILL
    deposit_count: float = 1.0
    deposit_amount: float = 1.0
    threat: float = 1.0
    max_cores: int = Corrosion.MAX_CORES

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorldConfig":
        """Build a config from saved data, ignoring keys this version does not know."""
        known = {field.name for field in fields(cls)}
        return cls(**{key: value for key, value in data.items() if key in known})


def make_config(
    map_type: str = DEFAULT_MAP_TYPE, difficulty: str = DEFAULT_DIFFICULTY
) -> WorldConfig:
    """Return the preset config for a map type and difficulty from MAP_TYPES and DIFFICULTIES."""
    return replace(
        WorldConfig(),
        map_type=map_type,
        difficulty=difficulty,
        rock_fill=MAP_TYPES[map_type],
        **DIFFICULTIES[difficulty],
    )
