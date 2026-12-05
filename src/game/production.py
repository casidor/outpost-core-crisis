"""Production statistics for the UI."""

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass
class ProductionStats:
    """Per-tick summary of processors by output resource, shown in the Production tab.

    pending: units being made, working: busy processors, starved: waiting for inputs,
    satisfied: idle because the target is reached.
    """

    pending: dict[str, int] = field(default_factory=dict)
    working: dict[str, int] = field(default_factory=dict)
    starved: dict[str, int] = field(default_factory=dict)
    satisfied: dict[str, int] = field(default_factory=dict)

    def clear(self) -> None:
        self.pending.clear()
        self.working.clear()
        self.starved.clear()
        self.satisfied.clear()

    def add_job(self, outputs: Mapping[str, int]) -> None:
        for kind, amount in outputs.items():
            self.pending[kind] = self.pending.get(kind, 0) + amount
            self.working[kind] = self.working.get(kind, 0) + 1

    def add_starved(self, outputs: Mapping[str, int]) -> None:
        for kind in outputs:
            self.starved[kind] = self.starved.get(kind, 0) + 1

    def add_satisfied(self, outputs: Mapping[str, int]) -> None:
        for kind in outputs:
            self.satisfied[kind] = self.satisfied.get(kind, 0) + 1
