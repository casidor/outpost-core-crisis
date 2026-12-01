from src.balance import Deposits
from src.world.entity import StateData
from src.world.layer import Layer
from src.world.terrain import TILE_TYPES

MAX_ATTEMPTS = 200
NEIGHBORS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


class Deposit:
    def __init__(self, kind, amount, capacity=None):
        self.kind = kind
        self.amount = amount
        self.capacity = amount if capacity is None else capacity

    def extract(self, n):
        taken = min(n, self.amount)
        self.amount -= taken
        return taken

    def to_dict(self) -> StateData:
        return {"kind": self.kind, "amount": self.amount, "capacity": self.capacity}

    @classmethod
    def from_dict(cls, data: StateData) -> "Deposit":
        return cls(data["kind"], data["amount"], data["capacity"])

    def __repr__(self):
        return f"Deposit({self.kind}, {self.amount}/{self.capacity})"

    @property
    def depleted(self):
        return self.amount <= 0


class DepositLayer(Layer):
    def extract(self, x, y, amount):
        deposit = self.get(x, y)
        if deposit is None:
            return 0
        taken = deposit.extract(amount)
        if taken:
            self.notify(x, y)
        return taken


def _is_free(deposits, terrain, x, y):
    return (
        deposits.in_bounds(x, y)
        and terrain.get(x, y) == TILE_TYPES["ground"]
        and deposits.get(x, y) is None
    )


def _grow_cluster(deposits, terrain, rng, kind, size, start):
    if not _is_free(deposits, terrain, *start):
        return False
    cells = [start]
    for _ in range(size * 10):
        if len(cells) >= size:
            break
        x, y = rng.choice(cells)
        dx, dy = rng.choice(NEIGHBORS)
        cell = (x + dx, y + dy)
        if cell not in cells and _is_free(deposits, terrain, *cell):
            cells.append(cell)
    for x, y in cells:
        deposits.set(x, y, Deposit(kind, Deposits.AMOUNT, Deposits.AMOUNT))
    return True


def _far_enough(centers, x, y):
    return all(
        abs(x - cx) + abs(y - cy) >= Deposits.MIN_CLUSTER_DISTANCE for cx, cy in centers
    )


def build_deposits(cols, rows, terrain, rng):
    deposits = DepositLayer(cols, rows)
    centers = []
    center_x, center_y = cols // 2, rows // 2

    spread = Deposits.START_SPREAD
    for kind, size in Deposits.START_CLUSTERS.items():
        for _ in range(MAX_ATTEMPTS):
            x = center_x + rng.randint(-spread, spread)
            y = center_y + rng.randint(-spread, spread)
            if _grow_cluster(deposits, terrain, rng, kind, size, (x, y)):
                centers.append((x, y))
                break

    for kind, (count, size_range) in Deposits.CLUSTERS.items():
        placed = 0
        for _ in range(MAX_ATTEMPTS):
            if placed >= count:
                break
            x = rng.randint(1, cols - 2)
            y = rng.randint(1, rows - 2)
            if not _far_enough(centers, x, y):
                continue
            size = rng.randint(*size_range)
            if _grow_cluster(deposits, terrain, rng, kind, size, (x, y)):
                centers.append((x, y))
                placed += 1
    return deposits