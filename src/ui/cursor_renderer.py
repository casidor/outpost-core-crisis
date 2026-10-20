import arcade

from src.ui.layer_renderer import LayerRenderer

CURSOR_COLOR = arcade.color.YELLOW


class CursorRenderer(LayerRenderer):
    def draw(self, cursor):
        left, bottom, width, height = self.cell_rect(cursor.x, cursor.y)
        arcade.draw_lbwh_rectangle_outline(
            left, bottom, width, height, CURSOR_COLOR, 3
        )