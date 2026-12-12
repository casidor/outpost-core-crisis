"""Frames around the hovered and the selected cell."""

import arcade
from arcade.types import RGBOrA255

from src.ui.render.layer_renderer import LayerRenderer
from src.world.layer import Cell

HOVER_COLOR = arcade.color.YELLOW
SELECTED_COLOR = arcade.color.WHITE


class HighlightRenderer(LayerRenderer):
    def draw(
        self,
        hover: Cell | None,
        selected: Cell | None,
        line_width: float = 3.0,
        hover_color: RGBOrA255 = HOVER_COLOR,
    ) -> None:
        if selected is not None:
            self._frame(selected, SELECTED_COLOR, line_width)
        if hover is not None and hover != selected:
            self._frame(hover, hover_color, line_width)

    def _frame(self, cell: Cell, color: RGBOrA255, line_width: float) -> None:
        left, bottom, width, height = self.cell_rect(*cell)
        arcade.draw_lbwh_rectangle_outline(left, bottom, width, height, color, line_width)
