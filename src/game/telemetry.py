"""Telemetry: CSV logs of a run for balance tuning."""

import csv
import math
from collections import Counter
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
from typing import Any

from src.game.director.director import find_megastructure
from src.game.network import NetworkSystem
from src.game.state import GameState
from src.game.systems.base import System
from src.world.buildings import Building, Shield
from src.world.resources import RESOURCES

TELEMETRY_DIR = Path("telemetry")
INTERVAL = 10.0
FINAL_INTERVAL = 2.0
COLUMNS = (
    "time",
    "threat",
    "threat_rate",
    "pressure",
    "phase",
    "stage",
    "mega_charge",
    "mega_hp",
    "center_hp",
    "corrosion_distance",
    "heat_total",
    *RESOURCES,
    "power_produced",
    "power_consumed",
    "supply_min",
    "buildings",
    "ruins",
    "shields_up",
    "cores",
    "core_power_max",
    "tentacles",
    "corrosion_cells",
    "cut_cells",
    "built",
    "events",
    "status",
)


class Telemetry(System):
    """Opt-in run log: a CSV row every INTERVAL seconds, every FINAL_INTERVAL in the final.

    Each row also lists the game events since the previous row and how many buildings
    of each kind stand, so a balance pass can see what happened and what was built.
    """

    def __init__(self, state: GameState, network: NetworkSystem) -> None:
        self.network = network
        self._next_time = 0.0
        self._finished = False
        self._events: Counter[str] = Counter()
        self._cut_cells = 0
        state.subscribe(self._on_event)
        TELEMETRY_DIR.mkdir(exist_ok=True)
        name = datetime.now().strftime("run_%Y-%m-%d_%H-%M-%S.csv")
        self._path = TELEMETRY_DIR / name
        self._write(COLUMNS)

    def update(self, state: GameState, delta_time: float) -> None:
        if self._finished:
            return
        if not state.playing:
            self._record(state)
            self._finished = True
        elif state.elapsed >= self._next_time:
            self._record(state)
            interval = FINAL_INTERVAL if state.director.final else INTERVAL
            self._next_time = state.elapsed + interval

    def _on_event(self, event: str, *args: Any) -> None:
        self._events[event] += 1
        if event == "tentacle_cut":
            self._cut_cells += args[0]

    def _write(self, row: Iterable[object]) -> None:
        with open(self._path, "a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(row)

    def _record(self, state: GameState) -> None:
        networks = self.network.networks
        buildings = [building for _, _, building in state.world.buildings.occupied()]
        standing = [building for building in buildings if not building.ruined]
        corrosion = state.world.corrosion
        mega = find_megastructure(state.world)
        center = next((building for building in buildings if building.vital), None)
        self._write((
            round(state.elapsed, 1),
            round(state.threat, 2),
            round(state.threat_rate, 3),
            round(state.director.pressure, 2),
            state.director.phase.value,
            state.director.stage if state.director.final else 0,
            round(mega.charge) if mega is not None else 0,
            round(mega.hp) if mega is not None else "",
            round(center.hp) if center is not None else 0,
            _corrosion_distance(corrosion.infected_cells(), mega or center),
            round(state.world.heat.total, 1),
            *(state.stock.get(kind) for kind in RESOURCES),
            round(sum(network.produced for network in networks), 1),
            round(sum(network.consumed for network in networks), 1),
            round(min((network.supply for network in networks), default=1.0), 2),
            len(standing),
            len(buildings) - len(standing),
            sum(1 for building in standing if isinstance(building, Shield) and building.active),
            len(corrosion.cores),
            max((core.power for core in corrosion.cores), default=0.0),
            sum(len(core.tentacles) for core in corrosion.cores),
            len(corrosion.infected_cells()),
            self._cut_cells,
            _counts(Counter(building.kind for building in standing)),
            _counts(self._events),
            state.status.value,
        ))
        self._events.clear()
        self._cut_cells = 0


def _corrosion_distance(cells: set[tuple[int, int]], target: Building | None) -> object:
    """Distance from target to the nearest infected cell, rounded; blank if none."""
    if target is None or not cells:
        return ""
    return round(min(math.dist((target.x, target.y), cell) for cell in cells), 1)


def _counts(counter: Counter[str]) -> str:
    """"name:count name:count" sorted by name, for one CSV cell."""
    return " ".join(f"{name}:{count}" for name, count in sorted(counter.items()))
