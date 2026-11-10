from src.input.controls import direction_for, pan_vector
from src.ui.building_renderer import BuildingRenderer
from src.ui.camera import WorldCamera
from src.ui.deposit_renderer import DepositRenderer
from src.ui.hover_renderer import HoverRenderer
from src.ui.layer_renderer import TILE_SIZE
from src.ui.terrain_renderer import TerrainRenderer
from src.ui.theme import BAR_HEIGHT

PAN_SPEED = 600  # пікселів екрана за секунду


class WorldRenderer:
    def __init__(self, game):
        self.game = game
        world = game.state.world
        self.terrain_renderer = TerrainRenderer(world)
        self.deposit_renderer = DepositRenderer(world)
        self.building_renderer = BuildingRenderer(world)
        self.hover_renderer = HoverRenderer(world)
        self.camera = WorldCamera(world)

        self.selected = None
        self.show_grid = True
        self.hover = None
        self.mouse = None  # None, якщо курсор над інтерфейсом
        self.held = set()

    def draw(self):
        with self.camera.activate():
            self.terrain_renderer.draw()
            self.deposit_renderer.draw()
            self.building_renderer.draw()
            if self.show_grid:
                self.terrain_renderer.draw_grid(1 / self.camera.zoom)
            self.hover_renderer.draw(self.hover, 3.0 / self.camera.zoom)

    def resize(self):
        self.camera.resize()

    def key_press(self, symbol):
        if direction_for(symbol) is not None:
            self.held.add(symbol)

    def key_release(self, symbol):
        self.held.discard(symbol)

    def release_keys(self):
        self.held.clear()

    def update(self, delta_time):
        self.game.update(delta_time)
        dx, dy = pan_vector(self.held)
        if dx or dy:
            step = PAN_SPEED / self.camera.zoom * delta_time
            self.camera.move(dx * step, dy * step)
        self.hover = self.cell_at(*self.mouse) if self.mouse else None

    def scroll(self, delta):
        self.camera.zoom_by(delta)

    def mouse_move(self, x, y, blocked):
        self.mouse = None if blocked else (x, y)

    def click(self, x, y):
        """Повертає причину, якщо будувати не вдалося, інакше порожній рядок."""
        cell = self.cell_at(x, y)
        if cell is None or self.selected is None:
            return ""
        ok, reason = self.game.build(self.selected, *cell)
        return "" if ok else reason

    def cell_at(self, screen_x, screen_y):
        if screen_y < BAR_HEIGHT:
            return None
        world_x, world_y = self.camera.to_world(screen_x, screen_y)
        x = int(world_x // TILE_SIZE)
        y = int(world_y // TILE_SIZE)
        if self.game.state.world.in_bounds(x, y):
            return x, y
        return None

    def select_tool(self, kind):
        self.selected = None if self.selected == kind else kind
        return self.selected

    def clear_tool(self):
        self.selected = None

    def toggle_grid(self):
        self.show_grid = not self.show_grid
        return self.show_grid