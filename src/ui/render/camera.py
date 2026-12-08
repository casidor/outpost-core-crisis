import arcade

from src.ui.render.layer_renderer import TILE_SIZE

MIN_ZOOM = 0.5
MAX_ZOOM = 2.0
ZOOM_STEP = 0.1

PADDING = 250


class WorldCamera:
    def __init__(self, world):
        self.camera = arcade.Camera2D()
        self.world_width = world.cols * TILE_SIZE
        self.world_height = world.rows * TILE_SIZE
        self.camera.position = (self.world_width / 2, self.world_height / 2)
        self.resize()

    @property
    def zoom(self):
        return self.camera.zoom

    def activate(self):
        return self.camera.activate()

    def resize(self):
        self.camera.match_window()
        self.clamp()

    def move(self, dx, dy):
        x, y = self.camera.position
        self.camera.position = (x + dx, y + dy)
        self.clamp()

    def zoom_by(self, steps):
        zoom = self.camera.zoom + steps * ZOOM_STEP
        self.camera.zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom))
        self.clamp()

    def zoom_at(self, screen_x, screen_y, steps):
        before_x, before_y = self.to_world(screen_x, screen_y)
        self.zoom_by(steps)
        after_x, after_y = self.to_world(screen_x, screen_y)
        self.move(before_x - after_x, before_y - after_y)

    def to_world(self, screen_x, screen_y):
        point = self.camera.unproject((screen_x, screen_y))
        return point[0], point[1]

    def to_cell(self, screen_x, screen_y):
        world_x, world_y = self.to_world(screen_x, screen_y)
        return int(world_x // TILE_SIZE), int(world_y // TILE_SIZE)

    def clamp(self):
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
    def _clamp_axis(value, view_size, low, high):
        if high - low <= view_size:
            return (low + high) / 2
        return max(low + view_size / 2, min(high - view_size / 2, value))