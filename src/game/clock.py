"""Game clock: pause, speed levels and fixed simulation ticks."""

SPEEDS = {1: 1.0, 2: 2.0, 3: 4.0}
TICKS_PER_SECOND = 20
TICK = 1 / TICKS_PER_SECOND
MAX_TICKS_PER_FRAME = 20


class Clock:
    """Game time control: pause, speed and fixed-step ticks.

    Real frame time is accumulated and cut into fixed TICK steps, so the simulation
    runs the same at any frame rate; at most MAX_TICKS_PER_FRAME run per frame.
    """

    def __init__(self) -> None:
        self.speed = 1
        self.paused = False
        self._accumulator = 0.0

    @property
    def rate(self) -> float:
        """Current time multiplier, 0 while paused."""
        return 0.0 if self.paused else SPEEDS[self.speed]

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def set_speed(self, speed: int) -> None:
        """Switch to a speed key from SPEEDS and unpause."""
        self.speed = speed
        self.paused = False

    def advance(self, delta_time: float) -> int:
        """Add real frame time and return how many simulation ticks to run now."""
        if self.paused:
            return 0
        self._accumulator += delta_time * SPEEDS[self.speed]
        ticks = int(self._accumulator // TICK)
        if ticks > MAX_TICKS_PER_FRAME:
            self._accumulator = 0.0
            return MAX_TICKS_PER_FRAME
        self._accumulator -= ticks * TICK
        return ticks
