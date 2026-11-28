class GridEntity:
    def __init__(self, *, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"{type(self).__name__}({self.x}, {self.y})"


class Damageable:
    def __init__(self, *, max_hp, **kwargs):
        super().__init__(**kwargs)
        self.max_hp = max_hp
        self._hp = max_hp

    @property
    def hp(self):
        return self._hp

    @hp.setter
    def hp(self, value):
        self._hp = max(0.0, min(value, self.max_hp))

    @property
    def destroyed(self):
        return self._hp <= 0

    def damage(self, amount):
        self.hp -= amount
        return self.destroyed
