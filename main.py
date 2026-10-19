import arcade

from src.world.grid import build_field
from src.ui.field_renderer import FieldRenderer

START_WIDTH = 1280
START_HEIGHT = 720
MIN_WIDTH = 960
MIN_HEIGHT = 540
TITLE = "Outpost: Core Crisis"
SHOW_GRID = True


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(START_WIDTH, START_HEIGHT, TITLE, resizable=True)
        self.set_minimum_size(MIN_WIDTH, MIN_HEIGHT)
        self.background_color = arcade.color.DARK_SLATE_GRAY
        arcade.enable_timings()

        self.field = build_field()
        self.renderer = FieldRenderer(self.field)

    def on_draw(self):
        self.clear()
        self.renderer.draw()
        if SHOW_GRID:
            self.renderer.draw_grid()
        fps = f"FPS: {arcade.get_fps():.0f}"
        arcade.draw_text(fps, 20, self.height - 30, arcade.color.LIGHT_GREEN, 16)


def main():
    GameWindow()
    arcade.run()


if __name__ == "__main__":
    main()