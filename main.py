import arcade

from src.input.controls import handle_held, handle_key
from src.input.cursor import Cursor
from src.ui.cursor_renderer import CursorRenderer
from src.ui.deposit_renderer import DepositRenderer
from src.ui.terrain_renderer import TerrainRenderer
from src.game.game import Game

START_WIDTH = 1280
START_HEIGHT = 720
MIN_WIDTH = 960
MIN_HEIGHT = 540
TITLE = "Outpost: Core Crisis"
SHOW_GRID = True
REPEAT_DELAY = 0.25
REPEAT_INTERVAL = 0.08


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(START_WIDTH, START_HEIGHT, TITLE, resizable=True)
        self.set_minimum_size(MIN_WIDTH, MIN_HEIGHT)
        self.background_color = arcade.color.DARK_SLATE_GRAY
        arcade.enable_timings()

        self.game = Game()
        world = self.game.state.world
        self.terrain_renderer = TerrainRenderer(world)
        self.deposit_renderer = DepositRenderer(world)
        self.cursor_renderer = CursorRenderer(world)
        self.cursor = Cursor(world.cols, world.rows)

        self.held = set()
        self.move_timer = 0.0

    def on_draw(self):
        self.clear()
        self.terrain_renderer.draw()
        self.terrain_renderer.draw()
        self.deposit_renderer.draw()
        if SHOW_GRID:
            self.terrain_renderer.draw_grid()
        if SHOW_GRID:
            self.terrain_renderer.draw_grid()
        self.cursor_renderer.draw(self.cursor)
        fps = f"FPS: {arcade.get_fps():.0f}"
        arcade.draw_text(fps, 20, self.height - 30, arcade.color.LIGHT_GREEN, 16)
        state = self.game.state
        status = f"Час: {state.time_left:.0f}  {state.status}"
        arcade.draw_text(status, 20, self.height - 60, arcade.color.WHITE, 16)

    def on_key_press(self, symbol, modifiers):
        self.held.add(symbol)
        self.move_timer = -REPEAT_DELAY
        handle_key(symbol, self.cursor)

    def on_key_release(self, symbol, modifiers):
        self.held.discard(symbol)

    def on_update(self, delta_time):
        self.game.update(delta_time)
        if not self.held:
            return
        self.move_timer += delta_time
        if self.move_timer >= REPEAT_INTERVAL:
            self.move_timer = 0.0
            handle_held(self.held, self.cursor)

    def on_mouse_press(self, x, y, button, modifiers):
        cell = self.terrain_renderer.cell_at(x, y)
        if cell is not None:
            self.cursor.x, self.cursor.y = cell


def main():
    GameWindow()
    arcade.run()


if __name__ == "__main__":
    main()