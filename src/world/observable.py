class Observable:
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._listeners = []

    def subscribe(self, callback):
        self._listeners.append(callback)

    def unsubscribe(self, callback):
        if callback in self._listeners:
            self._listeners.remove(callback)

    def emit(self, *args):
        for callback in self._listeners:
            callback(*args)
