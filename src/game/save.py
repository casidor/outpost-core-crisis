from src.game.state import GameState, Status
from src.game.stock import Stock
from src.world.buildings import BUILDING_TYPES, BuildingLayer
from src.world.deposits import Deposit, DepositLayer
from src.world.terrain import SYMBOL_TILES, TILE_SYMBOLS, TerrainLayer
from src.world.world import World

SAVE_VERSION = 1
SAVE_PATH = "save.txt"
DISABLED_FLAG = "off"


def _header_lines(state):
    resources = ",".join(f"{kind}:{amount}" for kind, amount in state.stock.amounts.items())
    header = {
        "version": SAVE_VERSION,
        "seed": state.world.seed,
        "elapsed": state.elapsed,
        "threat": state.threat,
        "status": state.status.value,
        "resources": resources,
        "targets": ",".join(f"{kind}:{amount}" for kind, amount in state.targets.items()),
    }
    return [f"{key}={value}" for key, value in header.items()]


def _terrain_lines(world):
    # зверху вниз, щоб у файлі карта виглядала так само, як на екрані
    return [
        "".join(TILE_SYMBOLS[world.terrain.get(x, y)] for x in range(world.cols))
        for y in reversed(range(world.rows))
    ]


def _deposit_lines(world):
    return [
        f"{x} {y} {d.kind} {d.amount} {d.capacity}"
        for x, y, d in world.deposits.occupied()
    ]


def _building_lines(world):
    return [
        f"{x} {y} {b.kind}" + ("" if b.enabled else f" {DISABLED_FLAG}")
        for x, y, b in world.buildings.occupied()
    ]


def save_game(game, path):
    state = game.state
    world = state.world
    lines = [
        *_header_lines(state),
        "",
        "[terrain]",
        *_terrain_lines(world),
        "[deposits]",
        *_deposit_lines(world),
        "[buildings]",
        *_building_lines(world),
    ]
    with open(path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")


class SaveError(Exception):
    pass


def _split_sections(text):
    sections = {"header": []}
    current = "header"
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            sections[current] = []
        else:
            sections[current].append(line)
    return sections


def _read_header(lines):
    return dict(line.split("=", 1) for line in lines)


def _read_resources(text):
    pairs = (item.split(":") for item in text.split(",") if item)
    return {kind: int(amount) for kind, amount in pairs}


def _read_terrain(lines):
    terrain = TerrainLayer(len(lines[0]), len(lines))
    # у файлі верхній рядок це найбільший y, тому розвертаємо
    for y, line in enumerate(reversed(lines)):
        for x, symbol in enumerate(line):
            terrain.set(x, y, SYMBOL_TILES[symbol])
    return terrain


def _read_deposits(lines, cols, rows):
    deposits = DepositLayer(cols, rows)
    for line in lines:
        x, y, kind, amount, *rest = line.split()
        capacity = int(rest[0]) if rest else None
        deposits.set(int(x), int(y), Deposit(kind, int(amount), capacity))
    return deposits


def _read_buildings(lines, cols, rows):
    buildings = BuildingLayer(cols, rows)
    for line in lines:
        x, y, kind, *flags = line.split()
        x, y = int(x), int(y)
        building = BUILDING_TYPES[kind].create(x, y)
        building.enabled = DISABLED_FLAG not in flags
        buildings.set(x, y, building)
    return buildings


def load_state(path):
    with open(path, encoding="utf-8") as file:
        sections = _split_sections(file.read())
    header = _read_header(sections["header"])
    if int(header.get("version", 0)) != SAVE_VERSION:
        raise SaveError("Непідтримувана версія збереження")

    terrain = _read_terrain(sections["terrain"])
    cols, rows = terrain.cols, terrain.rows
    world = World(
        cols,
        rows,
        terrain,
        _read_deposits(sections.get("deposits", []), cols, rows),
        _read_buildings(sections.get("buildings", []), cols, rows),
        int(header.get("seed", 0)),
    )
    state = GameState(world)
    state.stock = Stock(_read_resources(header.get("resources", "")))
    state.targets.update(_read_resources(header.get("targets", "")))
    state.elapsed = float(header.get("elapsed", 0.0))
    state.threat = float(header.get("threat", 0.0))
    state.status = Status(header.get("status", Status.PLAYING.value))
    return state
