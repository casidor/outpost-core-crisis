import arcade

from src.ui.render.layer_renderer import LayerRenderer

HOVER_COLOR = arcade.color.YELLOW
SELECTED_COLOR = arcade.color.WHITE


class HighlightRenderer(LayerRenderer):
    def draw(self, hover, selected, line_width=3.0):
        if selected is not None:
            self._frame(selected, SELECTED_COLOR, line_width)
        if hover is not None and hover != selected:
            self._frame(hover, HOVER_COLOR, line_width)

    def _frame(self, cell, color, line_width):
        left, bottom, width, height = self.cell_rect(*cell)
        arcade.draw_lbwh_rectangle_outline(left, bottom, width, height, color, line_width)
