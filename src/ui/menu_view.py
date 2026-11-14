import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UIView

from src.game.game import Game
from src.game.save import SAVE_PATH, SaveError
from src.ui.game_view import GameView
from src.ui.theme import FONT_SIZE_BIG
from src.ui.widgets import Button, Label

BUTTON_WIDTH = 300
BUTTON_HEIGHT = 50
NOTICE_SIZE = 14


class MenuView(UIView):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_GRAY

        self.notice = Label(color=arcade.color.ORANGE, size=NOTICE_SIZE)
        box = UIBoxLayout(
            vertical=True,
            space_between=16,
            children=[
                Label("Outpost: Core Crisis", size=FONT_SIZE_BIG),
                Button("Нова гра", self.new_game, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Завантажити", self.load_game, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Вийти", arcade.exit, BUTTON_WIDTH, BUTTON_HEIGHT),
                self.notice,
            ],
        )

        root = UIAnchorLayout()
        root.add(box, anchor_x="center", anchor_y="center")
        self.add_widget(root)

    def new_game(self):
        self.start(Game.new())

    def load_game(self):
        try:
            game = Game.from_save(SAVE_PATH)
        except (OSError, SaveError, KeyError, ValueError):
            self.notice.set_text("Немає збереження або файл пошкоджено")
            return
        self.start(game)

    def start(self, game):
        self.window.show_view(GameView(game, self.show_menu))

    def show_menu(self):
        self.window.show_view(MenuView())
