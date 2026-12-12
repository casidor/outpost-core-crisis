"""Hotkey bindings."""

from collections.abc import Callable
from dataclasses import dataclass

Handler = Callable[[], None]
Condition = Callable[[], bool]


@dataclass(frozen=True)
class HotkeyInfo:
    """A key and the short description shown for it in the help."""

    key: int
    label: str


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
    ) -> None:
        """Call handler on key, only while when() is true if a condition is given.

        A label makes the binding appear in infos; bindings without one stay hidden.
        """
        self._bindings.setdefault(key, []).append((handler, when))
        if label is not None:
            self._infos.append(HotkeyInfo(key, label))

    def handle(self, key: int) -> bool:
        """Run the first bound handler whose condition holds; True if one ran."""
        for handler, when in self._bindings.get(key, ()):
            if when is None or when():
                handler()
                return True
        return False
