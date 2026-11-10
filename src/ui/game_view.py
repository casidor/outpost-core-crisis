import arcade
from arcade.gui import UIView

from src.game.game import Game
from src.game.save import SAVE_PATH, save_game
from src.input.controls import direction_for, pan_vector
from src.ui.bottom_bar import BottomBar
from src.ui.building_renderer import BuildingRenderer
from src.ui.camera import WorldCamera
from src.ui.deposit_renderer import DepositRenderer
from src.ui.hover_renderer import HoverRenderer
from src.ui.hud import Hud
from src.ui.layer_renderer import TILE_SIZE
from src.ui.pause_menu import PauseMenu
from src.ui.terrain_renderer import TerrainRenderer
from src.ui.theme import BAR_HEIGHT

PAN_SPEED = 600  # пікселів екрана за секунду


class GameView(UIView):
    def __init__(self, game, on_menu):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_GRAY

        self.game = game
        self.on_menu = on_menu
        world = self.game.state.world
        self.terrain_renderer = TerrainRenderer(world)
        self.deposit_renderer = DepositRenderer(world)
        self.building_renderer = BuildingRenderer(world)
        self.hover_renderer = HoverRenderer(world)
        self.world_camera = WorldCamera(world)

        self.show_grid = True
        self.mouse = (0, 0)
        self.hover = None

        self.hud = Hud(self.game.state, self.restart)
        self.add_widget(self.hud.root)

        self.selected = None
        self.bottom_bar = BottomBar(
            self.select_tool, self.toggle_grid, self.pause, self.show_grid
        )
        self.add_widget(self.bottom_bar.root)

        self.paused = False
        self.pause_menu = PauseMenu(self.resume, self.save, self.on_menu)
        self.add_widget(self.pause_menu.root)

        self.held = set()

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.world_camera.resize()

    def on_draw(self):
        self.clear()
        with self.world_camera.activate():
            self.terrain_renderer.draw()
            self.deposit_renderer.draw()
            self.building_renderer.draw()
            if self.show_grid:
                self.terrain_renderer.draw_grid(1 / self.world_camera.zoom)
            self.hover_renderer.draw(self.hover, 3.0 / self.world_camera.zoom)
        self.ui.draw()

    def on_key_press(self, symbol, modifiers):
        if symbol == arcade.key.ESCAPE:
            if self.paused:
                self.resume()
            elif self.selected is not None:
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
            self.hud.toggle_fps()
            return
        if direction_for(symbol) is not None:
            self.held.add(symbol)

    def on_key_release(self, symbol, modifiers):
        self.held.discard(symbol)

    def on_update(self, delta_time):
        self.hud.update(arcade.get_fps(), delta_time)
        if self.paused:
            return
        self.game.update(delta_time)
        dx, dy = pan_vector(self.held)
        if dx or dy:
            step = PAN_SPEED / self.world_camera.zoom * delta_time
            self.world_camera.move(dx * step, dy * step)
        self.hover = self.cell_at(*self.mouse)

    def on_mouse_motion(self, x, y, dx, dy):
        self.mouse = (x, y)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.paused:
            return
        if button == arcade.MOUSE_BUTTON_RIGHT:
            self.clear_tool()
            return
        cell = self.cell_at(x, y)
        if cell is not None:
            self.try_build(*cell)

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if self.paused:
            return
        self.world_camera.zoom_by(scroll_y)

    def cell_at(self, screen_x, screen_y):
        if screen_y < BAR_HEIGHT:
            return None
        world_x, world_y = self.world_camera.to_world(screen_x, screen_y)
        x = int(world_x // TILE_SIZE)
        y = int(world_y // TILE_SIZE)
        if self.game.state.world.in_bounds(x, y):
            return x, y
        return None

    def toggle_grid(self):
        self.show_grid = not self.show_grid
        return self.show_grid

    def select_tool(self, kind):
        self.selected = None if self.selected == kind else kind
        self.bottom_bar.set_selected(self.selected)

    def clear_tool(self):
        self.selected = None
        self.bottom_bar.set_selected(None)

    def try_build(self, x, y):
        if self.selected is None:
            return
        ok, reason = self.game.build(self.selected, x, y)
        if not ok:
            self.hud.notify(reason)

    def pause(self):
        self.paused = True
        self.held.clear()
        self.pause_menu.visible = True

    def resume(self):
        self.paused = False
        self.pause_menu.visible = False

    def save(self):
        save_game(self.game, SAVE_PATH)
        self.hud.notify("Збережено")

    def restart(self):
        self.window.show_view(GameView(Game.new(), self.on_menu))