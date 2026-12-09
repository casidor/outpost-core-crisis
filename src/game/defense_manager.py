"""Defense commands."""

from src.game.commands import OK, CommandManager, Result
from src.game.corrosion import CorrosionSystem
from src.game.state import GameState
from src.world.buildings import PulseEmitter

Cell = tuple[int, int]


class DefenseManager(CommandManager):
    """Player commands for defense buildings (pulse firing)."""

    def __init__(self, state: GameState, corrosion: CorrosionSystem) -> None:
        super().__init__(state)
        self.corrosion = corrosion

    def check_pulse(self, emitter_cell: Cell) -> Result:
        emitter, reason = self._building_at(*emitter_cell)
        if emitter is None:
            return False, reason
        if not isinstance(emitter, PulseEmitter):
            return False, "Це не імпульсна установка"
        if emitter.ruined:
            return False, "Установку зруйновано"
        if not emitter.enabled:
            return False, "Установку вимкнено"
        if not emitter.full:
            return False, "Ще заряджається"
        return OK

    def fire_pulse(self, emitter_cell: Cell, target_cell: Cell) -> Result:
        """Spend a charged emitter to pulse target_cell if it is in range."""
        ok, reason = self.check_pulse(emitter_cell)
        if not ok:
            return False, reason
        emitter = self.state.world.buildings.get(*emitter_cell)
        assert isinstance(emitter, PulseEmitter)
        if not emitter.in_range(*target_cell):
            return False, "Поза радіусом дії"
        spec = emitter.spec
        emitter.spend()
        cuts = self.corrosion.apply_pulse(
            *target_cell, spec.radius, spec.strength, spec.core_damage
        )
        self.state.emit("pulse_fired", *target_cell, spec.radius)
        for lost in cuts:
            self.state.emit("tentacle_cut", lost)
        return OK
