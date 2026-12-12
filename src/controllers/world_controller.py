"""World controller: field interaction modes (select, build, aim)."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from src.game.commands import Result
from src.world.buildings import PulseEmitter
from src.world.layer import Cell

if TYPE_CHECKING:
    from src.game.game import Game
    from src.ui.render.camera import WorldCamera


class WorldController:
    """Turns clicks on the field into game commands; the UI reads its state to draw.

    Modes: no tool (a click selects a cell), a building tool (a click builds) or
    aiming (a click fires the chosen pulse emitter). blocks(x, y) tells whether a UI
    panel covers the screen point, so clicks through panels never reach the field.
    """

    def __init__(
        self, game: Game, camera: WorldCamera, blocks: Callable[[float, float], bool]
    ) -> None:
        self.game = game
        self.camera = camera
        self._blocks = blocks
        self.tool: str | None = None
        self.aiming: Cell | None = None
        self.selected_cell: Cell | None = None
        self.hover: Cell | None = None
        self._mouse: tuple[float, float] | None = None

    def update(self) -> None:
        """Refresh the hovered cell and drop aiming if its emitter is gone."""
        if self.aiming is not None and not self._emitter_exists(self.aiming):
            self.aiming = None
        if self._mouse is None or self._blocks(*self._mouse):
            self.hover = None
        else:
            self.hover = self.cell_at(*self._mouse)

    @property
    def placement(self) -> Result | None:
        """Whether the active tool fits on the hovered cell and why not; None if idle."""
        if self.tool is None or self.hover is None:
            return None
        return self.game.builder.can_build(self.tool, *self.hover)

    @property
    def mouse(self) -> tuple[float, float] | None:
        return self._mouse

    def mouse_move(self, x: float, y: float) -> None:
        self._mouse = (x, y)

    def click(self, x: float, y: float) -> str:
        """Handle a left click on the field; return a reason to show if it failed."""
        cell = self.cell_at(x, y)
        if cell is None:
            return ""
        if self.aiming is not None:
            ok, reason = self.game.defense.fire_pulse(self.aiming, cell)
            if ok:
                self.aiming = None
            return reason
        if self.tool is None:
            self.selected_cell = cell
            return ""
        ok, reason = self.game.builder.build(self.tool, *cell)
        return "" if ok else reason

    def cell_at(self, screen_x: float, screen_y: float) -> Cell | None:
        """Map cell under a screen point, or None outside the map."""
        x, y = self.camera.to_cell(screen_x, screen_y)
        if self.game.state.world.in_bounds(x, y):
            return x, y
        return None

    @property
    def busy(self) -> bool:
        """True while a building tool or pulse aiming is active."""
        return self.tool is not None or self.aiming is not None

    def select_tool(self, kind: str) -> str | None:
        """Pick a building tool, or drop it if it is already picked; returns the tool."""
        self.aiming = None
        self.tool = None if self.tool == kind else kind
        return self.tool

    def start_aim(self, cell: Cell) -> None:
        """Enter pulse aiming for the emitter at cell."""
        self.tool = None
        self.aiming = cell

    def deselect(self) -> None:
        self.selected_cell = None

    def clear_tool(self) -> None:
        self.tool = None
        self.aiming = None

    def _emitter_exists(self, cell: Cell) -> bool:
        building = self.game.state.world.buildings.get(*cell)
        return isinstance(building, PulseEmitter)
