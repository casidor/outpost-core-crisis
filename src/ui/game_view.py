import arcade
from arcade.gui import UIView

from src.game.game import Game
from src.game.save import SAVE_PATH, save_game
from src.input.controls import handle_held, handle_key
from src.input.cursor import Cursor
from src.ui.build_panel import BuildPanel
from src.ui.building_renderer import BuildingRenderer
from src.ui.cursor_renderer import CursorRenderer
from src.ui.deposit_renderer import DepositRenderer
from src.ui.hud import Hud
from src.ui.pause_menu import PauseMenu
from src.ui.terrain_renderer import TerrainRenderer

SHOW_GRID = True
REPEAT_DELAY = 0.25
REPEAT_INTERVAL = 0.08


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
        self.cursor_renderer = CursorRenderer(world)
        self.cursor = Cursor(world.cols, world.rows)

        self.hud = Hud(self.game.state, self.restart)
        self.add_widget(self.hud.root)

        self.selected = None
        self.build_panel = BuildPanel(self.select_tool)
        self.add_widget(self.build_panel.root)

        self.paused = False
        self.pause_menu = PauseMenu(self.resume, self.save, self.on_menu)
        self.add_widget(self.pause_menu.root)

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
        if symbol == arcade.key.SPACE:
            self.try_build(self.cursor.x, self.cursor.y)
            return
        self.held.add(symbol)
        self.move_timer = -REPEAT_DELAY
        handle_key(symbol, self.cursor)

    def on_key_release(self, symbol, modifiers):
        self.held.discard(symbol)

    def on_update(self, delta_time):
        if self.paused:
            self.hud.update(arcade.get_fps(), delta_time)
            return
        self.game.update(delta_time)
        self.hud.update(arcade.get_fps(), delta_time)
        if not self.held:
            return
        self.move_timer += delta_time
        if self.move_timer >= REPEAT_INTERVAL:
            self.move_timer = 0.0
            handle_held(self.held, self.cursor)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.paused:
            return
        if button == arcade.MOUSE_BUTTON_RIGHT:
            self.clear_tool()
            return
        cell = self.terrain_renderer.cell_at(x, y)
        if cell is None:
            return
        self.cursor.x, self.cursor.y = cell
        self.try_build(*cell)

    def select_tool(self, kind):
        self.selected = None if self.selected == kind else kind
        self.build_panel.set_selected(self.selected)

    def clear_tool(self):
        self.selected = None
        self.build_panel.set_selected(None)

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