"""Held keyboard state."""

from src.input.controls import pan_vector


class KeyState:
    """Which keys are held right now."""

    def __init__(self) -> None:
        self._held: set[int] = set()

    def press(self, symbol: int) -> None:
        self._held.add(symbol)

    def release(self, symbol: int) -> None:
        self._held.discard(symbol)

    def clear(self) -> None:
        """Forget held keys, e.g. when the window loses focus."""
        self._held.clear()

    def is_held(self, symbol: int) -> bool:
        return symbol in self._held

    def pan_vector(self) -> tuple[float, float]:
        return pan_vector(self._held)
