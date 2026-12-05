"""Smooth value noise used to add variety to corrosion path costs."""

from random import Random


def smooth_noise(cols: int, rows: int, rng: Random, scale: int) -> list[list[float]]:
    """Value noise in [0, 1): random values on a coarse grid every scale cells,
    smoothly interpolated in between. Makes tentacles meander instead of going straight.
    """
    grid_cols = cols // scale + 2
    grid_rows = rows // scale + 2
    grid = [[rng.random() for _ in range(grid_cols)] for _ in range(grid_rows)]
    return [
        [_sample(grid, x / scale, y / scale) for x in range(cols)] for y in range(rows)
    ]


def _sample(grid: list[list[float]], gx: float, gy: float) -> float:
    x0, y0 = int(gx), int(gy)
    tx, ty = _smoothstep(gx - x0), _smoothstep(gy - y0)
    top = _lerp(grid[y0][x0], grid[y0][x0 + 1], tx)
    bottom = _lerp(grid[y0 + 1][x0], grid[y0 + 1][x0 + 1], tx)
    return _lerp(top, bottom, ty)


def _smoothstep(t: float) -> float:
    return t * t * (3 - 2 * t)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t
