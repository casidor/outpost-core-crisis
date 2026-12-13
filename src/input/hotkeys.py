"""Hotkey bindings."""

from collections.abc import Callable
from dataclasses import dataclass

import arcade
from pyglet.window import key as pyglet_key

Handler = Callable[[], None]
Condition = Callable[[], bool]

CELL_ACTION_KEYS = {
    "demolish": (arcade.key.X, arcade.key.DELETE),
    "restore": (arcade.key.F,),
    "toggle": (arcade.key.T,),
    "aim": (arcade.key.I,),
}


def key_name(key: int) -> str:
    """Readable name of a key, e.g. X, Delete or 1."""
    return pyglet_key.symbol_string(key).lstrip("_").capitalize()


def action_label(text: str, command: str) -> str:
    """Button text with the main hotkey of an inspector command, if it has one."""
    keys = CELL_ACTION_KEYS.get(command)
    if keys is None:
        return text
    return f"{text} [{key_name(keys[0])}]"


def action_tooltip(text: str, command: str) -> str | None:
    """Button tooltip with the hotkeys of an inspector command, if it has any."""
    keys = CELL_ACTION_KEYS.get(command)
    if keys is None:
        return None
    return f"{text} ({' / '.join(key_name(key) for key in keys)})"


@dataclass(frozen=True)
class HotkeyInfo:
    """A key, its short description and the help group it is listed under."""

    key: int
    label: str
    group: str


class Hotkeys:
    """Key bindings with optional conditions; the first matching handler wins."""

    def __init__(self) -> None:
        self._bindings: dict[int, list[tuple[Handler, Condition | None]]] = {}
        self._infos: list[HotkeyInfo] = []

    @property
    def infos(self) -> tuple[HotkeyInfo, ...]:
        """Described bindings in the order they were bound."""
        return tuple(self._infos)

    def bind(
        self,
        key: int,
        handler: Handler,
        when: Condition | None = None,
        label: str | None = None,
        group: str = "",
    ) -> None:
        """Call handler on key, only while when() is true if a condition is given.

        A label makes the binding appear in infos under group; bindings without one
        stay hidden.
        """
        self._bindings.setdefault(key, []).append((handler, when))
        if label is not None:
            self._infos.append(HotkeyInfo(key, label, group))

    def handle(self, key: int) -> bool:
        """Run the first bound handler whose condition holds; True if one ran."""
        for handler, when in self._bindings.get(key, ()):
            if when is None or when():
                handler()
                return True
        return False
