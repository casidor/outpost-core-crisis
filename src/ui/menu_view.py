import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UIView

from src.game.game import Game
from src.game.save import SaveError, latest_save
from src.ui.game_view import GameView
from src.ui.save_menu import LOAD, SaveMenu
from src.ui.settings_menu import SettingsMenu
from src.ui.theme import FONT_SIZE_BIG
from src.ui.widgets import Button, Label

BUTTON_WIDTH = 300
BUTTON_HEIGHT = 50
NOTICE_SIZE = 14


class MenuView(UIView):
    def __init__(self, settings, music):
        super().__init__()
        self.settings = settings
        self.music = music
        self.background_color = arcade.color.DARK_SLATE_GRAY

        self.notice = Label(color=arcade.color.ORANGE, size=NOTICE_SIZE)
        self.box = UIBoxLayout(
            vertical=True,
            space_between=16,
            children=[
                Label("Outpost: Core Crisis", size=FONT_SIZE_BIG),
                *self._continue_buttons(),
                Button("Нова гра", self.new_game, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Завантажити", self.open_saves, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Налаштування", self.open_settings, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Вийти", arcade.exit, BUTTON_WIDTH, BUTTON_HEIGHT),
                self.notice,
            ],
        )

        self.settings_menu = SettingsMenu(
            settings, music, self.close_settings
        )
        self.save_menu = SaveMenu(LOAD, self.load_from, self.close_saves)

        root = UIAnchorLayout()
        root.add(self.box, anchor_x="center", anchor_y="center")
        self.add_widget(root)
        self.add_widget(self.settings_menu.root)
        self.add_widget(self.save_menu.root)

    def _continue_buttons(self):
        if latest_save() is None:
            return []
        return [Button("Продовжити", self.continue_game, BUTTON_WIDTH, BUTTON_HEIGHT)]

    def open_settings(self):
        self.box.visible = False
        self.settings_menu.visible = True

    def close_settings(self):
        self.settings_menu.visible = False
        self.box.visible = True

    def open_saves(self):
        self.notice.set_text("")
        self.box.visible = False
        self.save_menu.visible = True

    def close_saves(self):
        self.save_menu.visible = False
        self.box.visible = True

    def on_key_press(self, symbol, modifiers):
        if symbol == arcade.key.ESCAPE and self.save_menu.visible:
            self.save_menu.escape()
            return True
        if symbol == arcade.key.ESCAPE and self.settings_menu.visible:
            self.close_settings()
            return True
        return super().on_key_press(symbol, modifiers)

    def new_game(self):
        self.start(Game.new(self.settings.telemetry))

    def continue_game(self):
        path = latest_save()
        if path is not None:
            self.load_from(path)

    def load_from(self, path):
        try:
            game = Game.from_save(path)
        except (OSError, SaveError):
            self.close_saves()
            self.notice.set_text("Немає збереження або файл пошкоджено")
            return
        self.start(game)

    def start(self, game):
        self.window.show_view(GameView(game, self.show_menu, self.settings, self.music))

    def show_menu(self):
        self.window.show_view(MenuView(self.settings, self.music))
