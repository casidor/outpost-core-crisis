from src.world.layer import Layer


class BuildingLayer(Layer):
    def __init__(self, cols, rows):
        super().__init__(cols, rows)
        self._buildings = {}

    def _store(self, x, y, value):
        super()._store(x, y, value)
        if value is None:
            self._buildings.pop((x, y), None)
        else:
            self._buildings[(x, y)] = value

    def __len__(self):
        return len(self._buildings)

    def occupied(self):
        for (x, y), building in list(self._buildings.items()):
            yield x, y, building
