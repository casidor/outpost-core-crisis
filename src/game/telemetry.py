"""Telemetry: CSV logs of a run for balance tuning."""

import csv
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from src.game.network import NetworkSystem
from src.game.state import GameState
from src.game.systems.base import System
from src.world.resources import RESOURCES

TELEMETRY_DIR = Path("telemetry")
INTERVAL = 10.0
COLUMNS = (
    "time",
    "threat",
    "threat_rate",
    "pressure",
    "phase",
    "heat_total",
    *RESOURCES,
    "power_produced",
    "power_consumed",
    "buildings",
    "ruins",
    "cores",
    "corrosion_cells",
    "status",
)


class Telemetry(System):
    """Opt-in run log: writes a CSV row every INTERVAL seconds for balancing."""

    def __init__(self, network: NetworkSystem) -> None:
        self.network = network
        self._next_time = 0.0
        self._finished = False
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
            self._next_time += INTERVAL

    def _write(self, row: Iterable[object]) -> None:
        with open(self._path, "a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(row)

    def _record(self, state: GameState) -> None:
        networks = self.network.networks
        buildings = [building for _, _, building in state.world.buildings.occupied()]
        corrosion = state.world.corrosion
        self._write((
            round(state.elapsed, 1),
            round(state.threat, 2),
            round(state.threat_rate, 3),
            round(state.director.pressure, 2),
            state.director.phase.value,
            round(state.world.heat.total, 1),
            *(state.stock.get(kind) for kind in RESOURCES),
            round(sum(network.produced for network in networks), 1),
            round(sum(network.consumed for network in networks), 1),
            sum(1 for building in buildings if not building.ruined),
            sum(1 for building in buildings if building.ruined),
            len(corrosion.cores),
            len(corrosion.infected_cells()),
            state.status.value,
        ))
