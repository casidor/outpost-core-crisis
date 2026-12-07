"""Mouse gestures: press, click and drag per button."""

from collections.abc import Callable
from dataclasses import dataclass

DRAG_THRESHOLD = 4

PointHandler = Callable[[float, float], None]
HandlerTable = dict[int, list[PointHandler]]


@dataclass
class Press:
    """Where a button went down and whether it has turned into a drag."""

    x: float
    y: float
    dragging: bool = False


class MouseGestures:
    """Tells clicks from drags per mouse button and calls the bound handlers.

    A press becomes a drag after moving more than DRAG_THRESHOLD pixels; a release
    is a click only if the press never became a drag. So holding RMB pans the camera
    without also triggering a right click.
    """

    def __init__(self) -> None:
        self._presses: dict[int, Press] = {}
        self._press_handlers: HandlerTable = {}
        self._click_handlers: HandlerTable = {}
        self._drag_handlers: HandlerTable = {}

    @staticmethod
    def _bind(table: HandlerTable, button: int, handler: PointHandler) -> None:
        table.setdefault(button, []).append(handler)

    def bind_press(self, button: int, handler: PointHandler) -> None:
        self._bind(self._press_handlers, button, handler)

    def bind_click(self, button: int, handler: PointHandler) -> None:
        self._bind(self._click_handlers, button, handler)

    def bind_drag(self, button: int, handler: PointHandler) -> None:
        """Handler receives the movement (dx, dy), not the position."""
        self._bind(self._drag_handlers, button, handler)

    def press(self, x: float, y: float, button: int) -> None:
        self._presses[button] = Press(x, y)
        for handler in self._press_handlers.get(button, ()):
            handler(x, y)

    def drag(self, x: float, y: float, dx: float, dy: float, buttons: int) -> None:
        """Turn held presses into drags past the threshold and send them the movement.

        buttons is a bitmask of all held buttons, so several drags can run at once.
        """
        for button, press in self._presses.items():
            if not buttons & button:
                continue
            if not press.dragging:
                press.dragging = abs(x - press.x) + abs(y - press.y) > DRAG_THRESHOLD
            if press.dragging:
                for handler in self._drag_handlers.get(button, ()):
                    handler(dx, dy)

    def release(self, x: float, y: float, button: int) -> None:
        """End the press; fire click handlers only if it never became a drag."""
        press = self._presses.pop(button, None)
        if press is None or press.dragging:
            return
        for handler in self._click_handlers.get(button, ()):
            handler(x, y)

    def clear(self) -> None:
        self._presses.clear()
