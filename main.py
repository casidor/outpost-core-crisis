# import pyglet

# pyglet.options.text_antialiasing = False

import arcade

from src.game.game import Game
from src.ui.game_view import GameView
from src.ui.theme import load_fonts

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
    window.show_view(GameView(Game.new()))
    arcade.run()


if __name__ == "__main__":
    main()