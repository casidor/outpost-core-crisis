from src.ui.building_renderer import BuildingRenderer
from src.ui.deposit_renderer import DepositRenderer
from src.ui.hover_renderer import HoverRenderer
from src.ui.terrain_renderer import TerrainRenderer

GRID_LINE_WIDTH = 1.0
HOVER_LINE_WIDTH = 3.0


class WorldRenderer:
    def __init__(self, world, camera):
        self.camera = camera
        self.terrain_renderer = TerrainRenderer(world)
        self.deposit_renderer = DepositRenderer(world)
        self.building_renderer = BuildingRenderer(world)
        self.hover_renderer = HoverRenderer(world)
        self.show_grid = True

    def draw(self, hover):
        zoom = self.camera.zoom
        with self.camera.activate():
            self.terrain_renderer.draw()
            self.deposit_renderer.draw()
            self.building_renderer.draw()
            if self.show_grid:
                self.terrain_renderer.draw_grid(GRID_LINE_WIDTH / zoom)
            self.hover_renderer.draw(hover, HOVER_LINE_WIDTH / zoom)

    def toggle_grid(self):
        self.show_grid = not self.show_grid
        return self.show_grid
