from src.world.entity import Damageable, GridEntity


class Building(Damageable, GridEntity):
    is_node = False
    is_storage = False
    fires_pulse = False
    removable = True
    switchable = True

    def __init__(self, spec, kind, x, y):
        super().__init__(x=x, y=y, max_hp=spec.max_hp)
        self.spec = spec
        self.kind = kind
        self.enabled = True
        self.network = None
        self.power = 0.0

    @property
    def power_output(self):
        return self.spec.power_output if self.enabled else 0.0

    @property
    def power_use(self):
        return self.spec.power_use if self.enabled else 0.0

    @property
    def heat(self):
        if not self.enabled:
            return 0.0
        if self.spec.power_use > 0:
            return self.spec.heat * self.power
        return self.spec.heat

    @property
    def idle_reason(self) -> str | None:
        return None

    def update(self, state, delta_time):
        pass

    def on_destroyed(self, state):
        pass

    def __str__(self):
        return f"{self.spec.name} ({self.x}, {self.y})"

    def __repr__(self):
        return f"{type(self).__name__}({self.kind} at {self.x}, {self.y})"
