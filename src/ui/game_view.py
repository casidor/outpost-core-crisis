import arcade
from arcade.gui import UIView

from src.controllers.camera_controller import CameraController
from src.controllers.world_controller import WorldController
from src.game.game import Game
from src.game.save import SAVE_PATH, save_game
from src.input.hotkeys import Hotkeys
from src.input.keyboard import KeyState
from src.ui.camera import WorldCamera
from src.ui.interface import Interface
from src.ui.world_renderer import WorldRenderer


class GameView(UIView):
    def __init__(self, game, on_menu):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_GRAY

        self.game = game
        self.on_menu = on_menu
        self.paused = False

        self.camera = WorldCamera(game.state.world)
        self.renderer = WorldRenderer(game.state.world, self.camera)
        self.keys = KeyState()
        self.camera_controller = CameraController(self.camera, self.keys)
        self.controller = WorldController(game, self.camera)
        self.interface = Interface(
            game.state,
            self.renderer.show_grid,
            on_select=self.select_tool,
            on_toggle_grid=self.renderer.toggle_grid,
            on_pause=self.pause,
            on_resume=self.resume,
            on_save=self.save,
            on_menu=self.on_menu,
            on_restart=self.restart,
        )
        for root in self.interface.roots:
            self.add_widget(root)

        self.hotkeys = Hotkeys()
        self.hotkeys.bind(arcade.key.ESCAPE, self.escape)
        self.hotkeys.bind(arcade.key.F3, self.interface.toggle_fps, when=self.active)
        self.hotkeys.bind(arcade.key.R, self.restart, when=self.finished)

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.camera.resize()

    def on_draw(self):
        self.clear()
        self.renderer.draw(self.controller.hover)
        self.ui.draw()

    def on_key_press(self, symbol, modifiers):
        if self.hotkeys.handle(symbol):
            return True
        if self.active():
            self.keys.press(symbol)

    def on_key_release(self, symbol, modifiers):
        self.keys.release(symbol)

    def active(self):
        return not self.paused

    def finished(self):
        return self.active() and not self.game.state.playing

    def escape(self):
        if self.paused:
            self.resume()
        elif self.controller.selected is not None:
            self.clear_tool()
        else:
            self.pause()

    def on_update(self, delta_time):
        self.interface.update(arcade.get_fps(), delta_time)
        if not self.paused:
            self.game.update(delta_time)
            self.camera_controller.update(delta_time)
            self.controller.update()

    def on_mouse_motion(self, x, y, dx, dy):
        self.controller.mouse_move(x, y, self.interface.blocks(x, y))

    def on_mouse_press(self, x, y, button, modifiers):
        if self.paused or self.interface.blocks(x, y):
            return
        if button == arcade.MOUSE_BUTTON_RIGHT:
            self.clear_tool()
            return
        reason = self.controller.click(x, y)
        if reason:
            self.interface.notify(reason)

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if self.paused or self.interface.blocks(x, y):
            return
        self.camera_controller.scroll(scroll_y)

    def select_tool(self, kind):
        self.interface.set_selected(self.controller.select_tool(kind))

    def clear_tool(self):
        self.controller.clear_tool()
        self.interface.set_selected(None)

    def pause(self):
        self.paused = True
        self.keys.clear()
        self.interface.show_pause(True)

    def resume(self):
        self.paused = False
        self.interface.show_pause(False)

    def save(self):
        save_game(self.game, SAVE_PATH)
        self.interface.notify("Збережено")

    def restart(self):
        self.window.show_view(GameView(Game.new(), self.on_menu))