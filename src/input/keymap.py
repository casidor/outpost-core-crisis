"""Every hotkey of the game in one table: key, action name, label and help group.

GameView binds handlers to the action names; the help and button tooltips read
the same table, so a key is changed in one place.
"""

from dataclasses import dataclass

import arcade
from pyglet.window import key as pyglet_key

GENERAL = "Загальне"
CAMERA = "Камера"
TIME = "Час"
PANELS = "Панелі"
CELL = "Вибрана клітина"


@dataclass(frozen=True)
class KeyBinding:
    """Keys that run one action; the first key is the main one shown on buttons."""

    action: str
    keys: tuple[int, ...]
    label: str
    group: str


KEYMAP: tuple[KeyBinding, ...] = (
    KeyBinding("escape", (arcade.key.ESCAPE,), "Меню / скасувати", GENERAL),
    KeyBinding("help", (arcade.key.F1,), "Довідка", GENERAL),
    KeyBinding("music", (arcade.key.M,), "Музика", GENERAL),
    KeyBinding("fps", (arcade.key.F3,), "Показати FPS", GENERAL),
    KeyBinding("restart", (arcade.key.R,), "Нова гра після кінця", GENERAL),
    KeyBinding("center", (arcade.key.HOME,), "Камера до командного центру", CAMERA),
    KeyBinding("pause", (arcade.key.SPACE,), "Пауза", TIME),
    KeyBinding("speed_1", (arcade.key.KEY_1,), "Швидкість ×1", TIME),
    KeyBinding("speed_2", (arcade.key.KEY_2,), "Швидкість ×2", TIME),
    KeyBinding("speed_3", (arcade.key.KEY_3,), "Швидкість ×3", TIME),
    KeyBinding("build", (arcade.key.B,), "Панель будівництва", PANELS),
    KeyBinding("energy", (arcade.key.E,), "Панель енергії", PANELS),
    KeyBinding("production", (arcade.key.P,), "Панель виробництва", PANELS),
    KeyBinding("heat", (arcade.key.H,), "Карта тепла", PANELS),
    KeyBinding("demolish", (arcade.key.X, arcade.key.DELETE), "Знести", CELL),
    KeyBinding("restore", (arcade.key.F,), "Відновити руїну", CELL),
    KeyBinding("toggle", (arcade.key.T,), "Увімкнути / вимкнути", CELL),
    KeyBinding("aim", (arcade.key.I,), "Навести імпульс", CELL),
)

_BY_ACTION = {binding.action: binding for binding in KEYMAP}


def key_name(key: int) -> str:
    """Readable name of a key, e.g. X, Delete or 1."""
    return pyglet_key.symbol_string(key).lstrip("_").capitalize()


def keys_of(action: str) -> tuple[int, ...]:
    """Keys bound to an action; empty if it has none."""
    binding = _BY_ACTION.get(action)
    return binding.keys if binding is not None else ()


def action_label(text: str, action: str) -> str:
    """Button text with the action's main hotkey, if it has one."""
    keys = keys_of(action)
    if not keys:
        return text
    return f"{text} [{key_name(keys[0])}]"


def action_tooltip(text: str, action: str) -> str | None:
    """Button tooltip with all of the action's hotkeys, if it has any."""
    keys = keys_of(action)
    if not keys:
        return None
    return f"{text} ({' / '.join(key_name(key) for key in keys)})"
