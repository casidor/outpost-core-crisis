class Hotkeys:
    def __init__(self):
        self._bindings = {}

    def bind(self, key, handler, when=None):
        self._bindings.setdefault(key, []).append((handler, when))

    def handle(self, key):
        for handler, when in self._bindings.get(key, ()):
            if when is None or when():
                handler()
                return True
        return False
