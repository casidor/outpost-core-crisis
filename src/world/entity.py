from abc import ABC, abstractmethod
from typing import Any

StateData = dict[str, Any]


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

    def to_dict(self) -> StateData:
        return {"hp": self._hp}

    def restore(self, data: StateData) -> None:
        self.hp = data["hp"]


class Chargeable(ABC):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._charge = 0.0

    @property
    @abstractmethod
    def capacity(self) -> float: ...

    @property
    def charge(self):
        return self._charge

    @charge.setter
    def charge(self, value):
        self._charge = max(0.0, min(value, self.capacity))

    @property
    def full(self):
        return self._charge >= self.capacity

    def spend(self):
        if not self.full:
            return False
        self.charge = 0.0
        return True
