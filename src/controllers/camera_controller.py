"""Camera controller: keyboard pan, mouse drag and zoom."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.input.keyboard import KeyState
    from src.ui.render.camera import WorldCamera

PAN_SPEED = 600


class CameraController:
    """Moves the world camera from held keys, mouse drag and the wheel.

    Pan speed is divided by zoom so the map scrolls at the same screen speed
    at any zoom level.
    """

    def __init__(self, camera: WorldCamera, keys: KeyState) -> None:
        self.camera = camera
        self.keys = keys

    def update(self, delta_time: float) -> None:
        """Pan with WASD/arrows while they are held."""
        dx, dy = self.keys.pan_vector()
        if dx or dy:
            step = PAN_SPEED / self.camera.zoom * delta_time
            self.camera.move(dx * step, dy * step)

    def drag(self, dx: float, dy: float) -> None:
        """Pan by a mouse drag in screen pixels, so the map follows the cursor."""
        zoom = self.camera.zoom
        self.camera.move(-dx / zoom, -dy / zoom)

    def zoom_at(self, x: float, y: float, delta: float) -> None:
        """Zoom by wheel steps keeping the point under the cursor in place."""
        self.camera.zoom_at(x, y, delta)
