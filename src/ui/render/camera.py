"""Camera over the world: pan, zoom around the cursor, and screen-to-cell mapping."""

from contextlib import AbstractContextManager

import arcade

from src.ui.render.layer_renderer import TILE_SIZE
from src.world.layer import Cell
from src.world.world import World

MIN_ZOOM = 0.5
MAX_ZOOM = 2.0
ZOOM_STEP = 0.1

PADDING = 250


class WorldCamera:
    """Wraps arcade.Camera2D and keeps the view from drifting too far off the map."""

    def __init__(self, world: World) -> None:
        self.camera = arcade.Camera2D()
        self.world_width = world.cols * TILE_SIZE
        self.world_height = world.rows * TILE_SIZE
        self.camera.position = (self.world_width / 2, self.world_height / 2)
        self.resize()

    @property
    def zoom(self) -> float:
        return self.camera.zoom

    def activate(self) -> AbstractContextManager[arcade.Camera2D]:
        """Context manager: draw in world coordinates inside the with block."""
        return self.camera.activate()

    def resize(self) -> None:
        self.camera.match_window()
        self.clamp()

    def move(self, dx: float, dy: float) -> None:
        x, y = self.camera.position
        self.camera.position = (x + dx, y + dy)
        self.clamp()

    def center_on(self, cell: Cell) -> None:
        """Put the middle of a cell in the centre of the view."""
        x, y = cell
        self.camera.position = ((x + 0.5) * TILE_SIZE, (y + 0.5) * TILE_SIZE)
        self.clamp()

    def zoom_by(self, steps: float) -> None:
        zoom = self.camera.zoom + steps * ZOOM_STEP
        self.camera.zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom))
        self.clamp()

    def zoom_at(self, screen_x: float, screen_y: float, steps: float) -> None:
        """Zoom so that the world point under the cursor stays under the cursor."""
        before_x, before_y = self.to_world(screen_x, screen_y)
        self.zoom_by(steps)
        after_x, after_y = self.to_world(screen_x, screen_y)
        self.move(before_x - after_x, before_y - after_y)

    def to_world(self, screen_x: float, screen_y: float) -> tuple[float, float]:
        point = self.camera.unproject((screen_x, screen_y))
        return point[0], point[1]

    def to_cell(self, screen_x: float, screen_y: float) -> Cell:
        world_x, world_y = self.to_world(screen_x, screen_y)
        return int(world_x // TILE_SIZE), int(world_y // TILE_SIZE)

    def clamp(self) -> None:
        """Keep the view on the map plus PADDING; centre it on a small map."""
        window = arcade.get_window()
        zoom = self.camera.zoom
        view_w = window.width / zoom
        view_h = window.height / zoom
        pad = PADDING / zoom
        x, y = self.camera.position
        x = self._clamp_axis(x, view_w, -pad, self.world_width + pad)
        y = self._clamp_axis(y, view_h, -pad, self.world_height + pad)
        self.camera.position = (x, y)

    @staticmethod
    def _clamp_axis(value: float, view_size: float, low: float, high: float) -> float:
        if high - low <= view_size:
            return (low + high) / 2
        return max(low + view_size / 2, min(high - view_size / 2, value))