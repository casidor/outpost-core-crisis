# import pyglet

# pyglet.options.text_antialiasing = False

import arcade

from src.audio.music import Music
from src.settings import Settings
from src.ui.menu_view import MenuView
from src.ui.theme import load_fonts, set_ui_scale

START_WIDTH = 1280
START_HEIGHT = 720
MIN_WIDTH = 960
MIN_HEIGHT = 540
TITLE = "Outpost: Core Crisis"


def main():
    window = arcade.Window(START_WIDTH, START_HEIGHT, TITLE, resizable=True)
    window.set_minimum_size(MIN_WIDTH, MIN_HEIGHT)
    arcade.enable_timings()
    load_fonts()
    settings = Settings.load()
    set_ui_scale(settings.ui_scale)
    music = Music(settings)
    music.start()
    window.show_view(MenuView(settings, music))
    arcade.run()


if __name__ == "__main__":
    main()