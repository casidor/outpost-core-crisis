import arcade

from src.grid import build_field, TILE_TYPES

START_WIDTH = 1280
START_HEIGHT = 720
MIN_WIDTH = 960
MIN_HEIGHT = 540
TITLE = "Outpost: Core Crisis"
TILE_SIZE = 32
TILE_COLORS = {
    TILE_TYPES["ground"]: arcade.color.DARK_GREEN,
    TILE_TYPES["rock"]: arcade.color.GRAY
}
SHOW_GRID = True

def draw_field(field):
    for y, row in enumerate(field):
        for x, tile in enumerate(row):
            color = TILE_COLORS.get(tile, arcade.color.BLACK)
            left = x * TILE_SIZE
            bottom = y * TILE_SIZE
            width = TILE_SIZE
            height = TILE_SIZE
            arcade.draw_lbwh_rectangle_filled(left, bottom, width, height, color)

def draw_grid(field):
    for y in range(len(field) + 1):
        arcade.draw_line(0, y * TILE_SIZE, len(field[0]) * TILE_SIZE, y * TILE_SIZE, arcade.color.DIM_GRAY)
    for x in range(len(field[0]) + 1):
        arcade.draw_line(x * TILE_SIZE, 0, x * TILE_SIZE, len(field) * TILE_SIZE, arcade.color.DIM_GRAY)

class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(START_WIDTH, START_HEIGHT, TITLE, resizable=True)
        self.set_minimum_size(MIN_WIDTH, MIN_HEIGHT)
        self.background_color = arcade.color.DARK_SLATE_GRAY
        arcade.enable_timings()
        self.field = build_field()

    def on_draw(self):
        self.clear()
        draw_field(self.field)
        if SHOW_GRID:
            draw_grid(self.field)
        fps = f"FPS: {arcade.get_fps():.0f}"
        arcade.draw_text(fps, 20, self.height - 30, arcade.color.LIGHT_GREEN, 16)


def main():
    GameWindow()
    arcade.run()


if __name__ == "__main__":
    main()
    