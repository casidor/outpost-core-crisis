"""Ore deposits and their placement in square distance rings around the map center."""

from random import Random

from src.balance import Deposits
from src.world.config import WorldConfig
from src.world.entity import StateData
from src.world.layer import Cell, Layer
from src.world.terrain import TILE_TYPES, TerrainLayer

MAX_ATTEMPTS = 200
NEIGHBORS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


class Deposit:
    """A finite amount of one raw resource in a single cell."""

    def __init__(self, kind: str, amount: int, capacity: int | None = None) -> None:
        self.kind = kind
        self.amount = amount
        self.capacity = amount if capacity is None else capacity

    def extract(self, n: int) -> int:
        """Take up to n units and return how many were actually taken."""
        taken = min(n, self.amount)
        self.amount -= taken
        return taken

    def to_dict(self) -> StateData:
        return {"kind": self.kind, "amount": self.amount, "capacity": self.capacity}

    @classmethod
    def from_dict(cls, data: StateData) -> "Deposit":
        return cls(data["kind"], data["amount"], data["capacity"])

    def __repr__(self) -> str:
        return f"Deposit({self.kind}, {self.amount}/{self.capacity})"

    @property
    def depleted(self) -> bool:
        return self.amount <= 0


class DepositLayer(Layer[Deposit]):
    """Deposits on the field; depleted deposits stay in place as empty pits."""

    def extract(self, x: int, y: int, amount: int) -> int:
        """Mine from the deposit at (x, y) and notify listeners if anything was taken."""
        deposit = self.get(x, y)
        if deposit is None:
            return 0
        taken = deposit.extract(amount)
        if taken:
            self.notify(x, y)
        return taken


def _is_free(deposits: DepositLayer, terrain: TerrainLayer, x: int, y: int) -> bool:
    return (
        deposits.in_bounds(x, y)
        and terrain.get(x, y) == TILE_TYPES["ground"]
        and deposits.get(x, y) is None
    )


def _grow_cluster(
    deposits: DepositLayer,
    terrain: TerrainLayer,
    rng: Random,
    kind: str,
    size: int,
    start: Cell,
    amount: int,
) -> bool:
    """Grow a blob of up to size cells from start by random steps to free neighbors."""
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


def ring_distance(x: int, y: int, cx: int, cy: int) -> int:
    """Chebyshev distance, so distance rings are squares like the grid."""
    return max(abs(x - cx), abs(y - cy))


def _far_enough(centers: list[Cell], x: int, y: int) -> bool:
    return all(
        ring_distance(x, y, cx, cy) >= Deposits.MIN_CLUSTER_DISTANCE for cx, cy in centers
    )


def _near_rock(terrain: TerrainLayer, x: int, y: int) -> bool:
    return any(
        terrain.get(cx, cy) == TILE_TYPES["rock"]
        for cx, cy, _ in terrain.cells_around(x, y, Deposits.EDGE_RADIUS)
    )


def _amount(distance: int, multiplier: float) -> int:
    return round((Deposits.AMOUNT + distance * Deposits.AMOUNT_PER_DISTANCE) * multiplier)


def _place_cluster(
    deposits: DepositLayer,
    terrain: TerrainLayer,
    rng: Random,
    kind: str,
    size: int,
    center: Cell,
    ring: tuple[int, int],
    centers: list[Cell],
    multiplier: float,
    start: bool = False,
) -> bool:
    """Try random spots inside the ring until a cluster fits.

    Regular clusters keep MIN_CLUSTER_DISTANCE from other clusters and prefer spots
    near rock (open spots pass only with OPEN_CHANCE). Start clusters skip both rules.
    Farther clusters hold more ore.
    """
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


def build_deposits(
    cols: int, rows: int, terrain: TerrainLayer, rng: Random, config: WorldConfig
) -> DepositLayer:
    """Place start clusters next to the center, then the rest by kind in their rings."""
    deposits = DepositLayer(cols, rows)
    center = (cols // 2, rows // 2)
    centers: list[Cell] = []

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
