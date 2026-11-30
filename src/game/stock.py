from collections.abc import Mapping


class Stock:
    def __init__(self, amounts: Mapping[str, int] | None = None) -> None:
        self.amounts: dict[str, int] = dict(amounts or {})

    def get(self, kind: str) -> int:
        return self.amounts.get(kind, 0)

    def has(self, cost: Mapping[str, int]) -> bool:
        return all(self.get(kind) >= amount for kind, amount in cost.items())

    def take(self, cost: Mapping[str, int]) -> bool:
        if not self.has(cost):
            return False
        for kind, amount in cost.items():
            self.amounts[kind] = self.get(kind) - amount
        return True

    def add(self, produced: Mapping[str, int]) -> None:
        for kind, amount in produced.items():
            self.amounts[kind] = self.get(kind) + amount
