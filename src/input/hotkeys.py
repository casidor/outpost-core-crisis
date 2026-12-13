"""Hotkey dispatch: keys to handlers, with optional conditions."""

from collections.abc import Callable

Handler = Callable[[], None]
Condition = Callable[[], bool]


class Hotkeys:
    """Key bindings with optional conditions; the first matching handler wins."""

    def __init__(self) -> None:
        self._bindings: dict[int, list[tuple[Handler, Condition | None]]] = {}

    def bind(self, key: int, handler: Handler, when: Condition | None = None) -> None:
        """Call handler on key, only while when() is true if a condition is given."""
        self._bindings.setdefault(key, []).append((handler, when))

    def handle(self, key: int) -> bool:
        """Run the first bound handler whose condition holds; True if one ran."""
        for handler, when in self._bindings.get(key, ()):
            if when is None or when():
                handler()
                return True
        return False
