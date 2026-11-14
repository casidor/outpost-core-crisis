from src.input.controls import pan_vector


class KeyState:
    def __init__(self):
        self._held = set()

    def press(self, symbol):
        self._held.add(symbol)

    def release(self, symbol):
        self._held.discard(symbol)

    def clear(self):
        self._held.clear()

    def is_held(self, symbol):
        return symbol in self._held

    def pan_vector(self):
        return pan_vector(self._held)
