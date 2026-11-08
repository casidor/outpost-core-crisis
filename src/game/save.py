from src.world.terrain import TILE_SYMBOLS

SAVE_VERSION = 1


def _header_lines(state):
    resources = ",".join(f"{kind}:{amount}" for kind, amount in state.resources.items())
    header = {
        "version": SAVE_VERSION,
        "seed": state.world.seed,
        "elapsed": state.elapsed,
        "threat": state.threat,
        "status": state.status,
        "resources": resources,
    }
    return [f"{key}={value}" for key, value in header.items()]


def _terrain_lines(world):
    # зверху вниз, щоб у файлі карта виглядала так само, як на екрані
    return [
        "".join(TILE_SYMBOLS[world.terrain.get(x, y)] for x in range(world.cols))
        for y in reversed(range(world.rows))
    ]


def _deposit_lines(world):
    return [f"{x} {y} {d.kind} {d.amount}" for x, y, d in world.deposits.occupied()]


def _building_lines(world):
    return [f"{x} {y} {b.kind}" for x, y, b in world.buildings.occupied()]


def save_game(game, path):
    state = game.state
    world = state.world
    lines = [
        *_header_lines(state),
        "",
        "[terrain]", *_terrain_lines(world),
        "[deposits]", *_deposit_lines(world),
        "[buildings]", *_building_lines(world),
    ]
    with open(path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")