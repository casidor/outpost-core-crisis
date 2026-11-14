from dataclasses import dataclass

DRAG_THRESHOLD = 4


@dataclass
class Press:
    x: float
    y: float
    dragging: bool = False


class MouseGestures:
    def __init__(self):
        self._presses = {}
        self._press_handlers = {}
        self._click_handlers = {}
        self._drag_handlers = {}

    @staticmethod
    def _bind(table, button, handler):
        table.setdefault(button, []).append(handler)

    def bind_press(self, button, handler):
        self._bind(self._press_handlers, button, handler)

    def bind_click(self, button, handler):
        self._bind(self._click_handlers, button, handler)

    def bind_drag(self, button, handler):
        self._bind(self._drag_handlers, button, handler)

    def press(self, x, y, button):
        self._presses[button] = Press(x, y)
        for handler in self._press_handlers.get(button, ()):
            handler(x, y)

    def drag(self, x, y, dx, dy, buttons):
        for button, press in self._presses.items():
            if not buttons & button:
                continue
            if not press.dragging:
                press.dragging = abs(x - press.x) + abs(y - press.y) > DRAG_THRESHOLD
            if press.dragging:
                for handler in self._drag_handlers.get(button, ()):
                    handler(dx, dy)

    def release(self, x, y, button):
        press = self._presses.pop(button, None)
        if press is None or press.dragging:
            return
        for handler in self._click_handlers.get(button, ()):
            handler(x, y)

    def clear(self):
        self._presses.clear()
