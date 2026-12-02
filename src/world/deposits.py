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


def _grow_cluster(deposits, terrain, rng, kind, size, start, amount):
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
        deposits.set(x, y, Deposit(kind, amount, amount))
    return True


def ring_distance(x, y, cx, cy):
    return max(abs(x - cx), abs(y - cy))


def _far_enough(centers, x, y):
    return all(
        ring_distance(x, y, cx, cy) >= Deposits.MIN_CLUSTER_DISTANCE for cx, cy in centers
    )


def _near_rock(terrain, x, y):
    return any(
        terrain.get(cx, cy) == TILE_TYPES["rock"]
        for cx, cy, _ in terrain.cells_around(x, y, Deposits.EDGE_RADIUS)
    )


def _amount(distance, multiplier):
    return round((Deposits.AMOUNT + distance * Deposits.AMOUNT_PER_DISTANCE) * multiplier)


def _place_cluster(
    deposits, terrain, rng, kind, size, center, ring, centers, multiplier, start=False
):
    low, high = ring
    cx, cy = center
    for _ in range(MAX_ATTEMPTS):
        x = rng.randint(max(0, cx - high), min(deposits.cols - 1, cx + high))
        y = rng.randint(max(0, cy - high), min(deposits.rows - 1, cy + high))
        distance = ring_distance(x, y, cx, cy)
        if distance < low:
            continue
        if not start and not _far_enough(centers, x, y):
            continue
        if not start and not _near_rock(terrain, x, y) and rng.random() > Deposits.OPEN_CHANCE:
            continue
        if _grow_cluster(deposits, terrain, rng, kind, size, (x, y), _amount(distance, multiplier)):
            centers.append((x, y))
            return True
    return False


def build_deposits(cols, rows, terrain, rng, config):
    deposits = DepositLayer(cols, rows)
    center = (cols // 2, rows // 2)
    centers = []

    start_ring = (2, Deposits.START_SPREAD)
    for kind, size in Deposits.START_CLUSTERS.items():
        _place_cluster(
            deposits, terrain, rng, kind, size, center, start_ring, centers, 1.0, start=True
        )

    for kind, (count, size_range, ring) in Deposits.CLUSTERS.items():
        for _ in range(round(count * config.deposit_count)):
            size = rng.randint(*size_range)
            _place_cluster(
                deposits, terrain, rng, kind, size, center, ring, centers, config.deposit_amount
            )
    return deposits