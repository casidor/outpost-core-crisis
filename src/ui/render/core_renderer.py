import arcade

from src.ui.graphics import sprites
from src.ui.graphics.sprite_layout import CORE_FRAMES
from src.ui.render.layer_renderer import LayerRenderer

CORE_FPS = 4.0
HEAD_FPS = 8.0


class CoreRenderer(LayerRenderer):
    def __init__(self, world):
        super().__init__(world)
        self._sprites = arcade.SpriteList()
        self._time = 0.0

    def update(self, delta_time):
        self._time += delta_time

    def draw(self):
        core_frame = int(self._time * CORE_FPS) % CORE_FRAMES
        head_frame = int(self._time * HEAD_FPS) % CORE_FRAMES
        items = []
        for core in self.world.corrosion.cores:
            items.append((sprites.corrosion_core(core_frame), core.x, core.y))
            for tentacle in core.tentacles:
                if tentacle.head != (core.x, core.y):
                    items.append((sprites.tentacle_head(head_frame), *tentacle.head))
        self._sync(items)
        self._sprites.draw(pixelated=True)

    def _sync(self, items):
        while len(self._sprites) < len(items):
            self._sprites.append(arcade.Sprite())
        while len(self._sprites) > len(items):
            self._sprites.pop()
        for sprite, (texture, x, y) in zip(self._sprites, items):
            sprite.texture = texture
            sprite.position = self.cell_center(x, y)
