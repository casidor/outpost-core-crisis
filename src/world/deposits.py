from src.world.layer import Layer

DEPOSIT_POSITIONS = [(4, 4), (5, 4), (4, 5), (14, 12), (15, 12), (15, 13), (10, 16)]
DEPOSIT_AMOUNT = 500


class Deposit:
    def __init__(self, amount):
        self.amount = amount

    def extract(self, n):
        taken = min(n, self.amount)
        self.amount -= taken
        return taken

    @property
    def depleted(self):
        return self.amount <= 0


class DepositLayer(Layer):
    def all(self):
        found = []
        for y in range(self.rows):
            for x in range(self.cols):
                deposit = self.get(x, y)
                if deposit is not None:
                    found.append((x, y, deposit))
        return found


def build_deposits(cols, rows):
    deposits = DepositLayer(cols, rows)
    for x, y in DEPOSIT_POSITIONS:
        if deposits.in_bounds(x, y):
            deposits.set(x, y, Deposit(DEPOSIT_AMOUNT))
    return deposits