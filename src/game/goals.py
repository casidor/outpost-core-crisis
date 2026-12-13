"""Current goal for the player, worked out from the base every time it is asked.

Nothing is stored: a destroyed building simply brings its goal back. The steps
are checked in order and the first one not done is the goal; a corrosion core
with no pulse emitter to answer it jumps the queue, and once the megastructure
stands the goal is to keep it charging.
"""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field

from src.game.state import GameState
from src.world.buildings import Drill, Megastructure
from src.world.world import World


@dataclass(frozen=True)
class Goal:
    """Goal kind for the UI to name; stage is set for charging, urgent for threats."""

    kind: str
    stage: int = 0
    urgent: bool = False


@dataclass
class BaseSummary:
    """Standing (not ruined) buildings by kind and drills by the ore under them."""

    buildings: Counter[str] = field(default_factory=Counter)
    drills_on: Counter[str] = field(default_factory=Counter)
    megastructure: Megastructure | None = None


Check = Callable[[BaseSummary], bool]


def summarize_base(world: World) -> BaseSummary:
    summary = BaseSummary()
    for x, y, building in world.buildings.occupied():
        if isinstance(building, Megastructure):
            summary.megastructure = building
        if building.ruined:
            continue
        summary.buildings[building.spec.kind] += 1
        if isinstance(building, Drill):
            deposit = world.deposits.get(x, y)
            if deposit is not None:
                summary.drills_on[deposit.kind] += 1
    return summary


def _built(kind: str) -> Check:
    return lambda summary: summary.buildings[kind] > 0


def _mined(ore: str) -> Check:
    return lambda summary: summary.drills_on[ore] > 0


STEPS: tuple[tuple[str, Check], ...] = (
    ("drill_iron", _mined("iron")),
    ("drill_coal", _mined("coal")),
    ("coal_generator", _built("coal_generator")),
    ("smelter", _built("smelter")),
    ("drill_copper", _mined("copper")),
    ("wire_mill", _built("wire_mill")),
    ("drill_crystal", _mined("crystal")),
    ("assembler", _built("assembler")),
    ("pulse", _built("pulse")),
    ("quantum_lab", _built("quantum_lab")),
    ("megastructure", _built("megastructure")),
)


def current_goal(state: GameState) -> Goal | None:
    """The goal to show now; None once the megastructure is fully charged."""
    world = state.world
    summary = summarize_base(world)
    mega = summary.megastructure
    if mega is not None:
        if mega.ruined:
            return Goal("restore_megastructure", urgent=True)
        if mega.full:
            return None
        return Goal("charge", stage=mega.stage)
    if world.corrosion.cores and summary.buildings["pulse"] == 0:
        return Goal("pulse", urgent=True)
    for kind, done in STEPS:
        if not done(summary):
            return Goal(kind)
    return None
