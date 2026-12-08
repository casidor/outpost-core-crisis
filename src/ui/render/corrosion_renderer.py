"""Corrosion cells: blob-joined tiles that thicken with intensity."""

import arcade

from src.ui.graphics import sprites
from src.ui.graphics.sprite_layout import CORROSION_STAGES, CORROSION_VARIANTS
from src.ui.render.layer_renderer import SpriteLayerRenderer
from src.world.world import World

CORROSION_COLOR = (110, 30, 140)
MIN_ALPHA = 70
MAX_ALPHA = 210
REFRESH_INTERVAL = 0.25


def corrosion_color(intensity: float) -> arcade.types.Color:
    alpha = int(MIN_ALPHA + (MAX_ALPHA - MIN_ALPHA) * intensity)
    return arcade.types.Color(*CORROSION_COLOR, alpha)


def corrosion_stage(intensity: float) -> int:
    """Growth stage 0..CORROSION_STAGES-1 picked by intensity."""
    return max(0, min(CORROSION_STAGES - 1, int(intensity * CORROSION_STAGES)))


class CorrosionRenderer(SpriteLayerRenderer[float]):
    """Intensity grows without layer events, so all tiles are refreshed periodically."""

    def __init__(self, world: World) -> None:
        super().__init__(world, world.corrosion)
        self._refresh_left = 0.0

    def create_sprite(self, x: int, y: int, intensity: float) -> arcade.Sprite:
        center_x, center_y = self.cell_center(x, y)
        return arcade.Sprite(center_x=center_x, center_y=center_y)

    def update_sprite(self, sprite: arcade.Sprite, intensity: float) -> None:
        x, y = self.cell_of(sprite)
        mask = sprites.blob_mask(self.world.corrosion.infected, x, y)
        stage = corrosion_stage(intensity)
        variant = sprites.variant(x, y, CORROSION_VARIANTS)
        sprite.texture = sprites.corrosion(mask, stage, variant)

    def on_cell_changed(self, x: int, y: int, value: float | None) -> None:
        """A changed cell also changes how its neighbours join to it."""
        super().on_cell_changed(x, y, value)
        for dx, dy in sprites.NEIGHBOR_OFFSETS:
            neighbor = self._by_cell.get((x + dx, y + dy))
            intensity = self._layer.get(x + dx, y + dy)
            if neighbor is not None and intensity is not None:
                self.update_sprite(neighbor, intensity)

    def update(self, delta_time: float) -> None:
        self._refresh_left -= delta_time
        if self._refresh_left <= 0:
            self.refresh_all()
            self._refresh_left = REFRESH_INTERVAL
