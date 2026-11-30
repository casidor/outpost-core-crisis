from src.ui.aim_renderer import AimRenderer
from src.ui.building_renderer import BuildingRenderer
from src.ui.core_renderer import CoreRenderer
from src.ui.corrosion_renderer import CorrosionRenderer
from src.ui.deposit_renderer import DepositRenderer
from src.ui.heat_renderer import HeatRenderer
from src.ui.highlight_renderer import HighlightRenderer
from src.ui.network_renderer import NetworkRenderer
from src.ui.radius_renderer import RadiusRenderer
from src.ui.shield_renderer import ShieldRenderer
from src.ui.terrain_renderer import TerrainRenderer

GRID_LINE_WIDTH = 1.0
HIGHLIGHT_LINE_WIDTH = 3.0


class WorldRenderer:
    def __init__(self, world, camera, network):
        self.camera = camera
        self.terrain_renderer = TerrainRenderer(world)
        self.deposit_renderer = DepositRenderer(world)
        self.building_renderer = BuildingRenderer(world)
        self.network_renderer = NetworkRenderer(world, network)
        self.corrosion_renderer = CorrosionRenderer(world)
        self.core_renderer = CoreRenderer(world)
        self.heat_renderer = HeatRenderer(world)
        self.highlight_renderer = HighlightRenderer(world)
        self.aim_renderer = AimRenderer(world)
        self.shield_renderer = ShieldRenderer(world)
        self.radius_renderer = RadiusRenderer(world)
        self.show_grid = True
        self.show_heat = False

    def draw(self, hover, selected, tool, aiming):
        zoom = self.camera.zoom
        with self.camera.activate():
            self.terrain_renderer.draw()
            self.deposit_renderer.draw()
            if self.network_renderer.draw(zoom):
                self.building_renderer.refresh_all()
            self.building_renderer.draw()
            self.corrosion_renderer.draw()
            self.core_renderer.draw()
            self.shield_renderer.draw(HIGHLIGHT_LINE_WIDTH / zoom)
            if self.show_heat:
                self.heat_renderer.draw()
            self.network_renderer.draw_preview(tool, hover, zoom)
            self.radius_renderer.draw(tool, hover, selected, HIGHLIGHT_LINE_WIDTH / zoom)
            if self.show_grid:
                self.terrain_renderer.draw_grid(GRID_LINE_WIDTH / zoom)
            self.highlight_renderer.draw(hover, selected, HIGHLIGHT_LINE_WIDTH / zoom)
            self.aim_renderer.draw(aiming, hover, HIGHLIGHT_LINE_WIDTH / zoom)

    def update(self, delta_time):
        self.building_renderer.update(delta_time)
        self.corrosion_renderer.update(delta_time)
        self.core_renderer.update(delta_time)
        self.aim_renderer.update(delta_time)

    def toggle_grid(self):
        self.show_grid = not self.show_grid
        return self.show_grid

    def toggle_heat(self):
        self.show_heat = not self.show_heat
        return self.show_heat
