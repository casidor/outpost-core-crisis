"""Main menu: continue, new game, load, settings, help and quit over an animated backdrop."""

import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UISpace, UIView, UIWidget
from arcade.types import LBWH
from PIL import Image

from src.audio.music import Music
from src.game.game import Game
from src.game.save import SaveError, latest_save
from src.input.keymap import keys_of
from src.settings import Settings
from src.ui.menus.help_menu import HelpMenu
from src.ui.menus.save_menu import LOAD, SaveMenu
from src.ui.menus.settings_menu import SettingsMenu
from src.ui.theme import FONT_SIZE_BIG, ORANGE, px, set_ui_scale
from src.ui.ui_manager import LazyUIManager
from src.ui.views.game_view import GameView
from src.ui.views.menu_background import BACKDROP, MenuBackground
from src.ui.views.new_game_menu import NewGameMenu
from src.ui.widgets import Button, Label, Title
from src.world.config import WorldConfig

BUTTON_WIDTH = 320
BUTTON_HEIGHT = 52
NOTICE_SIZE = 14
TITLE_SIZE = FONT_SIZE_BIG + 12
SUBTITLE_SIZE = FONT_SIZE_BIG - 12
MARGIN_LEFT = 110
COLUMN_SHIFT = 40
SHADE_WIDTH = 0.35
SHADE_ALPHA = 215
SHADE_STEPS = 256


def make_shade_texture() -> arcade.Texture:
    """Horizontal gradient that darkens the left side behind the buttons."""
    image = Image.new("RGBA", (SHADE_STEPS, 1))
    for x in range(SHADE_STEPS):
        alpha = int(SHADE_ALPHA * (1 - x / SHADE_STEPS) ** 1.4)
        image.putpixel((x, 0), (10, 10, 18, alpha))
    return arcade.Texture(image, hash="menu:shade")


class MenuView(UIView):
    """Main menu screen; settings_open reopens settings after a UI scale change."""

    def __init__(
        self, settings: Settings, music: Music, settings_open: bool = False
    ) -> None:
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
                Title("OUTPOST", size=TITLE_SIZE),
                Title("CORE CRISIS", color=ORANGE, size=SUBTITLE_SIZE),
                UISpace(height=px(10)),
                *self._continue_buttons(),
                Button("Нова гра", self.open_new_game, BUTTON_WIDTH, BUTTON_HEIGHT, title=True),
                Button("Завантажити", self.open_saves, BUTTON_WIDTH, BUTTON_HEIGHT, title=True),
                Button("Налаштування", self.open_settings, BUTTON_WIDTH, BUTTON_HEIGHT, title=True),
                Button("Довідка", self.open_help, BUTTON_WIDTH, BUTTON_HEIGHT, title=True),
                Button("Вийти", arcade.exit, BUTTON_WIDTH, BUTTON_HEIGHT, title=True),
                self.notice,
            ],
        )

        self.settings_menu = SettingsMenu(settings, music, self.close_settings, self.change_ui_scale)
        self.save_menu = SaveMenu(LOAD, self.load_from, self.close_saves)
        self.new_game_menu = NewGameMenu(self.create_game, self.close_new_game)
        self.help_menu = HelpMenu(self.close_help)

        root = UIAnchorLayout()
        root.add(
            self.box,
            anchor_x="left",
            anchor_y="center",
            align_x=px(MARGIN_LEFT),
            align_y=px(COLUMN_SHIFT),
        )
        self.add_widget(root)
        self.add_widget(self.settings_menu.root)
        self.add_widget(self.save_menu.root)
        self.add_widget(self.new_game_menu.root)
        self.add_widget(self.help_menu.root)
        if settings_open:
            self.open_settings()

    def on_show_view(self) -> None:
        super().on_show_view()
        self.background.resize(self.window.width, self.window.height)

    def on_resize(self, width: int, height: int) -> None:
        super().on_resize(width, height)
        self.background.resize(width, height)

    def on_update(self, delta_time: float) -> None:
        """A scale change rebuilds the menu by replacing the view with a fresh one."""
        if self._rebuild_pending:
            self.window.show_view(MenuView(self.settings, self.music, settings_open=True))
            return
        self.background.update(delta_time)

    def on_draw(self) -> None:
        self.clear()
        self.background.draw()
        width, height = self.window.get_size()
        arcade.draw_texture_rect(self.shade, LBWH(0, 0, width * SHADE_WIDTH, height))
        self.ui.draw()

    def _continue_buttons(self) -> list[UIWidget]:
        """"Continue" button, only when there is a readable save."""
        if latest_save() is None:
            return []
        return [
            Button("Продовжити", self.continue_game, BUTTON_WIDTH, BUTTON_HEIGHT, title=True)
        ]

    def open_settings(self) -> None:
        self.box.visible = False
        self.settings_menu.visible = True

    def change_ui_scale(self, scale: float) -> None:
        set_ui_scale(scale)
        self._rebuild_pending = True

    def close_settings(self) -> None:
        self.settings_menu.visible = False
        self.box.visible = True

    def open_saves(self) -> None:
        self.notice.set_text("")
        self.box.visible = False
        self.save_menu.visible = True

    def close_saves(self) -> None:
        self.save_menu.visible = False
        self.box.visible = True

    def on_key_press(self, symbol: int, modifiers: int) -> bool | None:
        if symbol == arcade.key.ESCAPE and self.save_menu.visible:
            self.save_menu.escape()
            return True
        if symbol == arcade.key.ESCAPE and self.settings_menu.visible:
            self.close_settings()
            return True
        if symbol == arcade.key.ESCAPE and self.new_game_menu.visible:
            self.close_new_game()
            return True
        if symbol == arcade.key.ESCAPE and self.help_menu.visible:
            self.close_help()
            return True
        if symbol in keys_of("help") and (self.box.visible or self.help_menu.visible):
            self.toggle_help()
            return True
        return super().on_key_press(symbol, modifiers)

    def open_help(self) -> None:
        self.notice.set_text("")
        self.box.visible = False
        self.help_menu.visible = True

    def close_help(self) -> None:
        self.help_menu.visible = False
        self.box.visible = True

    def toggle_help(self) -> None:
        if self.help_menu.visible:
            self.close_help()
        else:
            self.open_help()

    def open_new_game(self) -> None:
        self.notice.set_text("")
        self.box.visible = False
        self.new_game_menu.visible = True

    def close_new_game(self) -> None:
        self.new_game_menu.visible = False
        self.box.visible = True

    def create_game(self, config: WorldConfig, seed: int) -> None:
        self.start(Game.new(self.settings.telemetry, config, seed))

    def continue_game(self) -> None:
        path = latest_save()
        if path is not None:
            self.load_from(path)

    def load_from(self, path: str) -> None:
        try:
            game = Game.from_save(path, self.settings.telemetry)
        except (OSError, SaveError):
            self.close_saves()
            self.notice.set_text("Немає збереження або файл пошкоджено")
            return
        self.start(game)

    def start(self, game: Game) -> None:
        self.window.show_view(GameView(game, self.show_menu, self.settings, self.music))

    def show_menu(self) -> None:
        self.window.show_view(MenuView(self.settings, self.music))
