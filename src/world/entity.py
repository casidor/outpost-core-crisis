"""Mixins for things that live on the grid: position, health and charge."""

from abc import ABC, abstractmethod
from typing import Any

StateData = dict[str, Any]


class GridEntity:
    """Something that occupies one cell of the field."""

    def __init__(self, *, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x}, {self.y})"


class Damageable:
    """Mixin with hit points clamped to [0, max_hp]; destroyed at 0 HP."""

    def __init__(self, *, max_hp: float, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.max_hp = max_hp
        self._hp = max_hp

    @property
    def hp(self) -> float:
        return self._hp

    @hp.setter
    def hp(self, value: float) -> None:
        self._hp = max(0.0, min(value, self.max_hp))

    @property
    def destroyed(self) -> bool:
        return self._hp <= 0

    def damage(self, amount: float) -> bool:
        """Subtract HP and return True if this hit destroyed the entity."""
        self.hp -= amount
        return self.destroyed

    def to_dict(self) -> StateData:
        return {"hp": self._hp}

    def restore(self, data: StateData) -> None:
        self.hp = data["hp"]


class Chargeable(ABC):
    """Mixin that stores energy up to an abstract capacity."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._charge = 0.0

    @property
    @abstractmethod
    def capacity(self) -> float: ...

    @property
    def charge(self) -> float:
        return self._charge

    @charge.setter
    def charge(self, value: float) -> None:
        self._charge = max(0.0, min(value, self.capacity))

    @property
    def full(self) -> bool:
        return self._charge >= self.capacity

    def spend(self) -> bool:
        """Empty a full charge and return True; return False if not full yet."""
        if not self.full:
            return False
        self.charge = 0.0
        return True
