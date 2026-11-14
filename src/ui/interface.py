from arcade.gui import UIWidget

from src.ui.bottom_bar import BottomBar
from src.ui.hud import Hud
from src.ui.pause_menu import PauseMenu
from src.ui.widgets import Blocker


class Interface:
    def __init__(
        self,
        state,
        show_grid,
        on_select,
        on_toggle_grid,
        on_pause,
        on_resume,
        on_save,
        on_menu,
        on_restart,
    ):
        self.hud = Hud(state, on_restart)
        self.bottom_bar = BottomBar(on_select, on_toggle_grid, on_pause, show_grid)
        self.pause_menu = PauseMenu(on_resume, on_save, on_menu)

    @property
    def roots(self):
        return [self.hud.root, self.bottom_bar.root, self.pause_menu.root]

    def blocks(self, x, y):
        return any(self._blocks_in(root, (x, y)) for root in self.roots)

    @classmethod
    def _blocks_in(cls, widget: UIWidget, point) -> bool:
        if not widget.visible:
            return False
        if isinstance(widget, Blocker) and widget.rect.point_in_rect(point):
            return True
        return any(cls._blocks_in(child, point) for child in widget.children)

    def update(self, fps, delta_time):
        self.hud.update(fps, delta_time)

    def notify(self, text):
        self.hud.notify(text)

    def toggle_fps(self):
        self.hud.toggle_fps()

    def set_selected(self, kind):
        self.bottom_bar.set_selected(kind)

    def show_pause(self, visible):
        self.pause_menu.visible = visible
        self.bottom_bar.set_enabled(not visible)