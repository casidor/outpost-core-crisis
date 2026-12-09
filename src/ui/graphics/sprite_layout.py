"""Where each sprite sits in its sheet: sheet sizes, rows and index formulas."""

from src.world.resources import RESOURCES

TILE_SIZE = 32
ITEM_SIZE = 24
ITEM_COLUMNS = {kind: index for index, kind in enumerate(RESOURCES)}

SHEETS = {
    "terrain": (6, 6),
    "rocks": (48, 768),
    "corrosion": (64, 2048),
    "deposits": (6, 24),
    "buildings": (8, 120),
    "cores": (8, 16),
    "ruins": (14, 14),
}

GROUND_VARIANTS = 3
ROCK_VARIANTS = 3
CORROSION_STAGES = 4
CORROSION_VARIANTS = 2
ORE_VARIANTS = 3
BODY_FRAMES = 4
DRILL_HEAD_FRAMES = 8
CORE_FRAMES = 4

DEPOSIT_OFFSETS = {"iron": 0, "crystal": 6, "copper": 12, "coal": 18}
BUILDING_ROWS = {
    "command_center": 0,
    "node": 1,
    "geothermal": 2,
    "megastructure": 3,
    "drill": 4,
    "pulse": 6,
    "shield": 7,
    "repair_station": 8,
    "smelter": 9,
    "wire_mill": 10,
    "assembler": 11,
    "quantum_lab": 12,
    "coal_generator": 13,
    "solar_panel": 14,
}
DRILL_HEAD_ROW = 5
CORE_ROW = 0
RUIN_COLUMNS = {
    "command_center": 0,
    "node": 1,
    "geothermal": 2,
    "megastructure": 3,
    "drill": 4,
    "pulse": 5,
    "shield": 6,
    "repair_station": 7,
    "smelter": 8,
    "wire_mill": 9,
    "assembler": 10,
    "quantum_lab": 11,
    "coal_generator": 12,
    "solar_panel": 13,
}
TENTACLE_HEAD_ROW = 1
BUILDING_COLUMNS = SHEETS["buildings"][0]


def ground_index(variant: int) -> int:
    return variant


def boulder_index(variant: int) -> int:
    return GROUND_VARIANTS + variant


def rock_index(mask: int, variant: int) -> int:
    """Rock tiles go mask by mask, ROCK_VARIANTS tiles for each neighbour mask."""
    return mask * ROCK_VARIANTS + variant


def corrosion_index(mask: int, stage: int, variant: int) -> int:
    """Corrosion tiles are grouped by mask, then by growth stage, then by variant."""
    return (mask * CORROSION_STAGES + stage) * CORROSION_VARIANTS + variant


def deposit_index(kind: str, variant: int, depleted: bool) -> int:
    """Each ore has ORE_VARIANTS full tiles followed by as many depleted ones."""
    return DEPOSIT_OFFSETS[kind] + (ORE_VARIANTS if depleted else 0) + variant


def building_index(kind: str, frame: int) -> int:
    return BUILDING_ROWS[kind] * BUILDING_COLUMNS + frame


def drill_head_index(frame: int) -> int:
    return DRILL_HEAD_ROW * BUILDING_COLUMNS + frame


def core_index(frame: int) -> int:
    return CORE_ROW * SHEETS["cores"][0] + frame


def tentacle_head_index(frame: int) -> int:
    return TENTACLE_HEAD_ROW * SHEETS["cores"][0] + frame


def ruin_index(kind: str) -> int:
    return RUIN_COLUMNS[kind]


def item_index(kind: str) -> int:
    return ITEM_COLUMNS[kind]
