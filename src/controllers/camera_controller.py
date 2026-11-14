PAN_SPEED = 600


class CameraController:
    def __init__(self, camera, keys):
        self.camera = camera
        self.keys = keys

    def update(self, delta_time):
        dx, dy = self.keys.pan_vector()
        if dx or dy:
            step = PAN_SPEED / self.camera.zoom * delta_time
            self.camera.move(dx * step, dy * step)

    def drag(self, dx, dy):
        zoom = self.camera.zoom
        self.camera.move(-dx / zoom, -dy / zoom)

    def zoom_at(self, x, y, delta):
        self.camera.zoom_at(x, y, delta)
