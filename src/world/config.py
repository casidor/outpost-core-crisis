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
        known = {field.name for field in fields(cls)}
        return cls(**{key: value for key, value in data.items() if key in known})


def make_config(
    map_type: str = DEFAULT_MAP_TYPE, difficulty: str = DEFAULT_DIFFICULTY
) -> WorldConfig:
    return replace(
        WorldConfig(),
        map_type=map_type,
        difficulty=difficulty,
        rock_fill=MAP_TYPES[map_type],
        **DIFFICULTIES[difficulty],
    )
