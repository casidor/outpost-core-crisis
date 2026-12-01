SPEEDS = {1: 1.0, 2: 2.0, 3: 4.0}
TICKS_PER_SECOND = 20
TICK = 1 / TICKS_PER_SECOND
MAX_TICKS_PER_FRAME = 20


class Clock:
    def __init__(self):
        self.speed = 1
        self.paused = False
        self._accumulator = 0.0

    @property
    def rate(self) -> float:
        return 0.0 if self.paused else SPEEDS[self.speed]

    def toggle_pause(self):
        self.paused = not self.paused

    def set_speed(self, speed):
        self.speed = speed
        self.paused = False

    def advance(self, delta_time):
        if self.paused:
            return 0
        self._accumulator += delta_time * SPEEDS[self.speed]
        ticks = int(self._accumulator // TICK)
        if ticks > MAX_TICKS_PER_FRAME:
            self._accumulator = 0.0
            return MAX_TICKS_PER_FRAME
        self._accumulator -= ticks * TICK
        return ticks
