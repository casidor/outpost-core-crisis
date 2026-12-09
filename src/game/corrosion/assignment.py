"""Matching heads to attack slots."""


def assign_greedy(costs: list[list[float]]) -> list[int]:
    """Give every row a different column, taking the cheapest free pair first.

    costs[row][column] is how much it costs to give that column to that row; there are
    at least as many columns as rows. Returns the chosen column for each row. Greedy:
    fast and usually good, but not always the best total (see the Hungarian algorithm).
    """
    pairs = sorted(
        (cost, row, column)
        for row, line in enumerate(costs)
        for column, cost in enumerate(line)
    )
    chosen = [-1] * len(costs)
    taken: set[int] = set()
    for _, row, column in pairs:
        if chosen[row] == -1 and column not in taken:
            chosen[row] = column
            taken.add(column)
    return chosen
