import arcade

from src.ui.layer_renderer import LayerRenderer

INSET = 4


class BuildingRenderer(LayerRenderer):
    def draw(self):
        for x, y, building in self.world.buildings.occupied():
            left, bottom, width, height = self.cell_rect(x, y)
            arcade.draw_lbwh_rectangle_filled(
                left + INSET,
                bottom + INSET,
                width - 2 * INSET,
                height - 2 * INSET,
                building.spec.color,
            )