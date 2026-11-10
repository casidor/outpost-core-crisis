import arcade
from arcade.gui import UIView

from src.game.game import Game
from src.game.save import SAVE_PATH, save_game
from src.ui.interface import Interface
from src.ui.world_renderer import WorldRenderer


class GameView(UIView):
    def __init__(self, game, on_menu):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_GRAY

        self.game = game
        self.on_menu = on_menu
        self.paused = False

        self.world = WorldRenderer(game)
        self.interface = Interface(
            game.state,
            self.world.show_grid,
            on_select=self.select_tool,
            on_toggle_grid=self.world.toggle_grid,
            on_pause=self.pause,
            on_resume=self.resume,
            on_save=self.save,
            on_menu=self.on_menu,
            on_restart=self.restart,
        )
        for root in self.interface.roots:
            self.add_widget(root)

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.world.resize()

    def on_draw(self):
        self.clear()
        self.world.draw()
        self.ui.draw()

    def on_key_press(self, symbol, modifiers):
        if symbol == arcade.key.ESCAPE:
            if self.paused:
                self.resume()
            elif self.world.selected is not None:
                self.clear_tool()
            else:
                self.pause()
            return True
        if self.paused:
            return
        if symbol == arcade.key.R and not self.game.state.playing:
            self.restart()
            return
        if symbol == arcade.key.F3:
            self.interface.toggle_fps()
            return
        self.world.key_press(symbol)

    def on_key_release(self, symbol, modifiers):
        self.world.key_release(symbol)

    def on_update(self, delta_time):
        self.interface.update(arcade.get_fps(), delta_time)
        if not self.paused:
            self.world.update(delta_time)

    def on_mouse_motion(self, x, y, dx, dy):
        self.world.mouse_move(x, y, self.interface.blocks(x, y))

    def on_mouse_press(self, x, y, button, modifiers):
        if self.paused or self.interface.blocks(x, y):
            return
        if button == arcade.MOUSE_BUTTON_RIGHT:
            self.clear_tool()
            return
        reason = self.world.click(x, y)
        if reason:
            self.interface.notify(reason)

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if self.paused or self.interface.blocks(x, y):
            return
        self.world.scroll(scroll_y)

    def select_tool(self, kind):
        self.interface.set_selected(self.world.select_tool(kind))

    def clear_tool(self):
        self.world.clear_tool()
        self.interface.set_selected(None)

    def pause(self):
        self.paused = True
        self.world.release_keys()
        self.interface.show_pause(True)

    def resume(self):
        self.paused = False
        self.interface.show_pause(False)

    def save(self):
        save_game(self.game, SAVE_PATH)
        self.interface.notify("Збережено")

    def restart(self):
        self.window.show_view(GameView(Game.new(), self.on_menu))