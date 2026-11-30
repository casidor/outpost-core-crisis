from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.ui import ui_atlas
from src.ui.widgets import Label

PADDING = 10
SPACE = 2
OFFSET = 16


class HoverInfo:
    def __init__(self):
        self.box = UIBoxLayout(vertical=True, space_between=SPACE, align="left")
        self.box.with_padding(all=PADDING)
        self.box.with_background(texture=ui_atlas.panel(None))
        self.box.visible = False
        self.root = UIAnchorLayout()
        self.root.add(self.box)
        self._lines = []
        self._position = None

    def update(self, lines, position):
        if not lines or position is None:
            self.box.visible = False
            return
        if lines != self._lines:
            self._lines = lines
            self.box.clear()
            for line in lines:
                self.box.add(Label(line))
        if position != self._position:
            self._position = position
            self.root.remove(self.box)
            self.root.add(self.box, **self._placement(*position))
        self.box.visible = True

    def _placement(self, x, y):
        screen = self.root.rect
        if x > screen.width / 2:
            horizontal = {"anchor_x": "right", "align_x": x - OFFSET - screen.width}
        else:
            horizontal = {"anchor_x": "left", "align_x": x + OFFSET}
        if y > screen.height / 2:
            vertical = {"anchor_y": "top", "align_y": y - OFFSET - screen.height}
        else:
            vertical = {"anchor_y": "bottom", "align_y": y + OFFSET}
        return horizontal | vertical
