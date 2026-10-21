from src.world.layer import Layer

DEPOSIT_AMOUNT = 500
DEPOSIT_SPECS = [
    (4, 4, "iron"),
    (5, 4, "iron"),
    (4, 5, "iron"),
    (14, 12, "crystal"),
    (15, 12, "crystal"),
    (15, 13, "crystal"),
    (10, 16, "iron"),
]


class Deposit:
    def __init__(self, kind, amount):
        self.kind = kind
        self.amount = amount

    def extract(self, n):
        taken = min(n, self.amount)
        self.amount -= taken
        return taken

    @property
    def depleted(self):
        return self.amount <= 0


class DepositLayer(Layer):
    pass


def build_deposits(cols, rows):
    deposits = DepositLayer(cols, rows)
    for x, y, kind in DEPOSIT_SPECS:
        if deposits.in_bounds(x, y):
            deposits.set(x, y, Deposit(kind, DEPOSIT_AMOUNT))
    return deposits