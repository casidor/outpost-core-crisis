import arcade

START_WIDTH = 1280
START_HEIGHT = 720
MIN_WIDTH = 960
MIN_HEIGHT = 540
TITLE = "Outpost: Core Crisis"


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(START_WIDTH, START_HEIGHT, TITLE, resizable=True)
        self.set_minimum_size(MIN_WIDTH, MIN_HEIGHT)
        self.background_color = arcade.color.DARK_SLATE_GRAY
        arcade.enable_timings()

    def on_draw(self):
        self.clear()
        arcade.draw_text(TITLE, 20, self.height - 40, arcade.color.WHITE, 24)
        fps = f"FPS: {arcade.get_fps():.0f}"
        arcade.draw_text(fps, 20, self.height - 70, arcade.color.LIGHT_GREEN, 16)

    def on_resize(self, width: int, height: int):
        super().on_resize(width, height)


def main():
    GameWindow()
    arcade.run()


if __name__ == "__main__":
    main()