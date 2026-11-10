import arcade

from src.ui.layer_renderer import LayerRenderer

HOVER_COLOR = arcade.color.YELLOW


class HoverRenderer(LayerRenderer):
    def draw(self, cell, line_width=3.0):
        if cell is None:
            return
        left, bottom, width, height = self.cell_rect(*cell)
        arcade.draw_lbwh_rectangle_outline(
            left, bottom, width, height, HOVER_COLOR, line_width
        )