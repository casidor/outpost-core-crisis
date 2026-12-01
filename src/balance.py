from typing import Final


class Corrosion:
    THREAT_RATE: Final = 0.009
    MAX_CORES: Final = 3
    POWER_HEAT: Final = 100.0
    MIN_POWER: Final = 0.5
    MAX_POWER: Final = 2.0
    SPAWN_DISTANCE: Final = 25
    GROWTH_RATE: Final = 0.05
    DAMAGE_RATE: Final = 5.0
    CORE_HP: Final = 400.0
    TENTACLE_STEP: Final = 1.5
    TENTACLE_MAX_SIDE: Final = 2
    PATH_NOISE: Final = 2.0
    TARGET_TOLERANCE: Final = 0.1
    WITHER_RATE: Final = 0.15
    REGROW_DELAY: Final = 15.0
    SHIELD_COST: Final = 50.0
    SHIELD_HIT_DAMAGE: Final = 20.0
    SHIELD_CONTACT_RATE: Final = 2.0
    SHIELDED_TARGET_FACTOR: Final = 0.5
    GROUND_COST: Final = 1.0
    DEPOSIT_COST: Final = 2.0
    INFECTED_COST: Final = 0.5


class Deposits:
    AMOUNT: Final = 500
    START_CLUSTERS: Final = {"iron": 4, "coal": 3}
    START_SPREAD: Final = 5
    CLUSTERS: Final = {
        "iron": (6, (4, 7)),
        "copper": (5, (4, 6)),
        "crystal": (4, (3, 5)),
        "coal": (5, (4, 6)),
    }
    MIN_CLUSTER_DISTANCE: Final = 5
