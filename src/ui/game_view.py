import arcade
from arcade.gui import UIView

from src.game.game import Game
from src.input.controls import handle_held, handle_key
from src.input.cursor import Cursor
from src.ui.building_renderer import BuildingRenderer
from src.ui.cursor_renderer import CursorRenderer
from src.ui.deposit_renderer import DepositRenderer
from src.ui.hud import Hud
from src.ui.terrain_renderer import TerrainRenderer

SHOW_GRID = True
REPEAT_DELAY = 0.25
REPEAT_INTERVAL = 0.08


class GameView(UIView):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_GRAY

        self.game = Game()
        world = self.game.state.world
        self.terrain_renderer = TerrainRenderer(world)
        self.deposit_renderer = DepositRenderer(world)
        self.building_renderer = BuildingRenderer(world)
        self.cursor_renderer = CursorRenderer(world)
        self.cursor = Cursor(world.cols, world.rows)

        self.hud = Hud(self.game.state)
        self.add_widget(self.hud.root)

        self.held = set()
        self.move_timer = 0.0

    def on_draw(self):
        self.clear()
        self.terrain_renderer.draw()
        self.deposit_renderer.draw()
        self.building_renderer.draw()
        if SHOW_GRID:
            self.terrain_renderer.draw_grid()
        self.cursor_renderer.draw(self.cursor)
        self.ui.draw()

    def on_key_press(self, symbol, modifiers):
        if symbol == arcade.key.F3:
            self.hud.toggle_fps()
            return
        self.held.add(symbol)
        self.move_timer = -REPEAT_DELAY
        handle_key(symbol, self.cursor)

    def on_key_release(self, symbol, modifiers):
        self.held.discard(symbol)

    def on_update(self, delta_time):
        self.game.update(delta_time)
        self.hud.update(arcade.get_fps())
        if not self.held:
            return
        self.move_timer += delta_time
        if self.move_timer >= REPEAT_INTERVAL:
            self.move_timer = 0.0
            handle_held(self.held, self.cursor)

    def on_mouse_press(self, x, y, button, modifiers):
        cell = self.terrain_renderer.cell_at(x, y)
        if cell is not None:
            self.cursor.x, self.cursor.y = cell