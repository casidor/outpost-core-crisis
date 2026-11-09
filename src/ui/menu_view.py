import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UIFlatButton, UILabel, UIView

from src.game.game import Game
from src.game.save import SAVE_PATH, SaveError
from src.ui.game_view import GameView
from src.ui.theme import FONT_NAME, FONT_SIZE_BIG, TEXT_COLOR, button_style

BUTTON_WIDTH = 300
BUTTON_HEIGHT = 50


class MenuView(UIView):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_GRAY

        title = UILabel(
            text="Outpost: Core Crisis",
            font_name=FONT_NAME,
            font_size=FONT_SIZE_BIG,
            text_color=TEXT_COLOR,
        )
        self.notice = UILabel(
            text="", font_name=FONT_NAME, font_size=14, text_color=arcade.color.ORANGE
        )

        box = UIBoxLayout(vertical=True, space_between=16)
        box.add(title)
        box.add(self._button("Нова гра", self.new_game))
        box.add(self._button("Завантажити", self.load_game))
        box.add(self._button("Вийти", arcade.exit))
        box.add(self.notice)

        root = UIAnchorLayout()
        root.add(box, anchor_x="center", anchor_y="center")
        self.add_widget(root)

    @staticmethod
    def _button(text, handler):
        button = UIFlatButton(
            text=text, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, style=button_style()
        )
        button.event("on_click")(lambda event: handler())
        return button

    def new_game(self):
        self.start(Game.new())

    def load_game(self):
        try:
            game = Game.from_save(SAVE_PATH)
        except (OSError, SaveError, KeyError, ValueError):
            self.notice.text = "Немає збереження або файл пошкоджено"
            return
        self.start(game)

    def start(self, game):
        self.window.show_view(GameView(game, self.show_menu))

    def show_menu(self):
        self.window.show_view(MenuView())