import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UISpace, UIView
from arcade.types import LBWH
from PIL import Image

from src.game.game import Game
from src.game.save import SaveError, latest_save
from src.ui.game_view import GameView
from src.ui.menu_background import BACKDROP, MenuBackground
from src.ui.save_menu import LOAD, SaveMenu
from src.ui.settings_menu import SettingsMenu
from src.ui.theme import DIM_TEXT_COLOR, FONT_SIZE_BIG, ORANGE, px, set_ui_scale
from src.ui.ui_manager import LazyUIManager
from src.ui.widgets import Button, Label

BUTTON_WIDTH = 320
BUTTON_HEIGHT = 52
NOTICE_SIZE = 14
TITLE_SIZE = FONT_SIZE_BIG + 12
SUBTITLE_SIZE = FONT_SIZE_BIG - 12
MARGIN_LEFT = 110
MARGIN_BOTTOM = 36
COLUMN_SHIFT = 40
SHADE_WIDTH = 0.35
SHADE_ALPHA = 215
SHADE_STEPS = 256
FOOTER = "KHNURE · Python Labs"


def make_shade_texture() -> arcade.Texture:
    image = Image.new("RGBA", (SHADE_STEPS, 1))
    for x in range(SHADE_STEPS):
        alpha = int(SHADE_ALPHA * (1 - x / SHADE_STEPS) ** 1.4)
        image.putpixel((x, 0), (10, 10, 18, alpha))
    return arcade.Texture(image, hash="menu:shade")


class MenuView(UIView):
    def __init__(self, settings, music, settings_open=False):
        super().__init__()
        self.ui = LazyUIManager()
        self._rebuild_pending = False
        self.settings = settings
        self.music = music
        self.background_color = BACKDROP
        self.background = MenuBackground()
        self.shade = make_shade_texture()

        self.notice = Label(color=arcade.color.ORANGE, size=NOTICE_SIZE)
        self.box = UIBoxLayout(
            vertical=True,
            space_between=px(14),
            align="left",
            children=[
                Label("OUTPOST", size=TITLE_SIZE),
                Label("CORE CRISIS", color=ORANGE, size=SUBTITLE_SIZE),
                UISpace(height=px(10)),
                *self._continue_buttons(),
                Button("Нова гра", self.new_game, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Завантажити", self.open_saves, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Налаштування", self.open_settings, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Вийти", arcade.exit, BUTTON_WIDTH, BUTTON_HEIGHT),
                self.notice,
            ],
        )

        self.settings_menu = SettingsMenu(settings, music, self.close_settings, self.change_ui_scale)
        self.save_menu = SaveMenu(LOAD, self.load_from, self.close_saves)

        root = UIAnchorLayout()
        root.add(
            self.box,
            anchor_x="left",
            anchor_y="center",
            align_x=px(MARGIN_LEFT),
            align_y=px(COLUMN_SHIFT),
        )
        root.add(
            Label(FOOTER, color=DIM_TEXT_COLOR),
            anchor_x="left",
            anchor_y="bottom",
            align_x=px(MARGIN_LEFT),
            align_y=px(MARGIN_BOTTOM),
        )
        self.add_widget(root)
        self.add_widget(self.settings_menu.root)
        self.add_widget(self.save_menu.root)
        if settings_open:
            self.open_settings()

    def on_show_view(self):
        super().on_show_view()
        self.background.resize(self.window.width, self.window.height)

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.background.resize(width, height)

    def on_update(self, delta_time):
        if self._rebuild_pending:
            self.window.show_view(MenuView(self.settings, self.music, settings_open=True))
            return
        self.background.update(delta_time)

    def on_draw(self):
        self.clear()
        self.background.draw()
        width, height = self.window.get_size()
        arcade.draw_texture_rect(self.shade, LBWH(0, 0, width * SHADE_WIDTH, height))
        self.ui.draw()

    def _continue_buttons(self):
        if latest_save() is None:
            return []
        return [Button("Продовжити", self.continue_game, BUTTON_WIDTH, BUTTON_HEIGHT)]

    def open_settings(self):
        self.box.visible = False
        self.settings_menu.visible = True

    def change_ui_scale(self, scale):
        set_ui_scale(scale)
        self._rebuild_pending = True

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
