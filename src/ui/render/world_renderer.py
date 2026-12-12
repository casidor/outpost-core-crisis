"""Draws the whole world in order, from terrain up to the cursor highlights."""

from src.game.network import NetworkSystem
from src.ui.render.aim_renderer import AimRenderer
from src.ui.render.building_renderer import BuildingRenderer
from src.ui.render.camera import WorldCamera
from src.ui.render.core_renderer import CoreRenderer
from src.ui.render.corrosion_renderer import CorrosionRenderer
from src.ui.render.deposit_renderer import DepositRenderer
from src.ui.render.ghost_renderer import GhostRenderer
from src.ui.render.heat_renderer import HeatRenderer
from src.ui.render.highlight_renderer import HOVER_COLOR, HighlightRenderer
from src.ui.render.network_renderer import NetworkRenderer
from src.ui.render.radius_renderer import RadiusRenderer
from src.ui.render.shield_renderer import ShieldRenderer
from src.ui.render.terrain_renderer import TerrainRenderer
from src.ui.theme import GREEN, RED
from src.world.layer import Cell
from src.world.world import World

GRID_LINE_WIDTH = 1.0
HIGHLIGHT_LINE_WIDTH = 3.0


class WorldRenderer:
    """Owns every layer renderer and draws them through the world camera."""

    def __init__(
        self, world: World, camera: WorldCamera, network: NetworkSystem
    ) -> None:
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
        self.ghost_renderer = GhostRenderer(world)
        self.shield_renderer = ShieldRenderer(world)
        self.radius_renderer = RadiusRenderer(world)
        self.show_heat = False

    def draw(
        self,
        hover: Cell | None,
        selected: Cell | None,
        tool: str | None,
        aiming: Cell | None,
        fits: bool = False,
    ) -> None:
        """Draw the world; tool is the kind being placed, aiming a pulse emitter.

        fits says whether the tool can be built on the hovered cell.
        """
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
            self.ghost_renderer.draw(tool, hover, fits)
            self.network_renderer.draw_preview(tool, hover, zoom)
            self.radius_renderer.draw(tool, hover, selected, HIGHLIGHT_LINE_WIDTH / zoom)
            if tool is not None:
                self.terrain_renderer.draw_grid(GRID_LINE_WIDTH / zoom)
            hover_color = HOVER_COLOR if tool is None else (GREEN if fits else RED)
            self.highlight_renderer.draw(
                hover, selected, HIGHLIGHT_LINE_WIDTH / zoom, hover_color
            )
            self.aim_renderer.draw(aiming, hover, HIGHLIGHT_LINE_WIDTH / zoom)

    def update(self, delta_time: float) -> None:
        self.building_renderer.update(delta_time)
        self.corrosion_renderer.update(delta_time)
        self.core_renderer.update(delta_time)
        self.aim_renderer.update(delta_time)

    def toggle_heat(self) -> bool:
        """Switch the heat overlay and return whether it is now shown."""
        self.show_heat = not self.show_heat
        return self.show_heat
