"""Balance constants in one place, grouped by system."""

from typing import Final


class Corrosion:
    """Corrosion cores, tentacles, growth and damage."""

    THREAT_RATE: Final = 0.009
    MAX_CORES: Final = 3
    POWER_HEAT: Final = 100.0
    MIN_POWER: Final = 0.5
    MAX_POWER: Final = 2.0
    SPAWN_DISTANCE: Final = 25
    GROWTH_RATE: Final = 0.05
    HEAD_DAMAGE: Final = 12.0
    TRAIL_DAMAGE: Final = 1.0
    CORE_HP: Final = 400.0
    TENTACLE_STEP: Final = 1.5
    TENTACLE_MAX_SIDE: Final = 2
    PATH_NOISE: Final = 2.0
    TARGET_TOLERANCE: Final = 0.1
    ISLAND_RADIUS: Final = 8
    FOCUS_SHARE: Final = 0.4
    APPROACH_RADIUS: Final = 8
    SECTOR_COST: Final = 8.0
    SECTOR_SHARE: Final = 0.5
    KEEP_BONUS: Final = 3.0
    WITHER_RATE: Final = 0.15
    REGROW_DELAY: Final = 15.0
    SHIELD_COST: Final = 50.0
    SHIELD_HIT_DAMAGE: Final = 20.0
    SHIELD_CONTACT_RATE: Final = 2.0
    SHIELDED_TARGET_FACTOR: Final = 0.5
    GROUND_COST: Final = 1.0
    DEPOSIT_COST: Final = 2.0
    INFECTED_COST: Final = 0.5


class Director:
    """Virus director pacing, pressure and core empowerment."""

    BASE_PAUSE: Final = 60.0
    MAX_PAUSE_FACTOR: Final = 2.5
    WARNING_TIME: Final = 15.0
    SPAWN_ATTEMPTS: Final = 200
    BUILDING_DISTANCE: Final = 12
    MERCY: Final = 0.6
    RUIN_WINDOW: Final = 60.0
    RUIN_SATURATION: Final = 5
    EMPOWER_POWER: Final = 0.25
    MAX_CORE_POWER: Final = 3.0
    MAX_TENTACLES: Final = 3


class Terrain:
    """Cave generation."""

    ROCK_FILL: Final = 0.45
    SMOOTH_STEPS: Final = 4
    ROCK_BIRTH: Final = 5
    ROCK_SURVIVE: Final = 4
    SAFE_RADIUS: Final = 6


class Deposits:
    """Deposit placement and amounts."""

    AMOUNT: Final = 500
    AMOUNT_PER_DISTANCE: Final = 6
    START_CLUSTERS: Final = {"iron": 4, "coal": 3}
    START_SPREAD: Final = 6
    CLUSTERS: Final = {
        "iron": (6, (4, 7), (10, 50)),
        "coal": (5, (4, 6), (10, 50)),
        "copper": (5, (4, 6), (15, 50)),
        "crystal": (4, (3, 5), (32, 50)),
    }
    MIN_CLUSTER_DISTANCE: Final = 6
    EDGE_RADIUS: Final = 2
    OPEN_CHANCE: Final = 0.25


class Endgame:
    """Megastructure charging: stages and the pressure they bring."""

    STAGES: Final = 3
    CHARGING_HEAT: Final = 20.0
    TENTACLE_SPEEDUP: Final = 1.5
    EXTRA_CORES: Final = 1
    NEAR_SPAWN_DISTANCE: Final = 15
    NEAR_SPAWN_MAX_DISTANCE: Final = 25
    WARNING_TIME: Final = 8.0
    FOCUS_SHARE: Final = 0.6
    LAST_STAGE_SHARE: Final = 0.8
