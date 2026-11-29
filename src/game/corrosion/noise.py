def smooth_noise(cols, rows, rng, scale):
    grid_cols = cols // scale + 2
    grid_rows = rows // scale + 2
    grid = [[rng.random() for _ in range(grid_cols)] for _ in range(grid_rows)]
    return [
        [_sample(grid, x / scale, y / scale) for x in range(cols)] for y in range(rows)
    ]


def _sample(grid, gx, gy):
    x0, y0 = int(gx), int(gy)
    tx, ty = _smoothstep(gx - x0), _smoothstep(gy - y0)
    top = _lerp(grid[y0][x0], grid[y0][x0 + 1], tx)
    bottom = _lerp(grid[y0 + 1][x0], grid[y0 + 1][x0 + 1], tx)
    return _lerp(top, bottom, ty)


def _smoothstep(t):
    return t * t * (3 - 2 * t)


def _lerp(a, b, t):
    return a + (b - a) * t
