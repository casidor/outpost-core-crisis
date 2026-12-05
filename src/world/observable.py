"""Minimal observer used by world layers and the game state to publish changes."""

from collections.abc import Callable
from typing import Any

Listener = Callable[..., None]


class Observable:
    """Keeps a list of listeners and calls each of them on every emit."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._listeners: list[Listener] = []

    def subscribe(self, callback: Listener) -> None:
        """Start calling callback on every emitted event."""
        self._listeners.append(callback)

    def unsubscribe(self, callback: Listener) -> None:
        """Stop calling callback; unknown callbacks are ignored."""
        if callback in self._listeners:
            self._listeners.remove(callback)

    def emit(self, *args: Any) -> None:
        """Call every listener with the same positional arguments."""
        for callback in self._listeners:
            callback(*args)
