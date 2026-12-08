from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.ui.graphics import ui_atlas
from src.ui.theme import px
from src.ui.widgets import Label

PADDING = 10
GAP = 4


class Tooltip:
    def __init__(self):
        self.label = Label(" ")
        self.box = UIBoxLayout(children=[self.label])
        self.box.with_padding(all=px(PADDING))
        self.box.with_background(texture=ui_atlas.panel(None))
        self.box.visible = False
        self.root = UIAnchorLayout()
        self.root.add(self.box)
        self._target = None

    def update(self, button):
        if button is self._target:
            return
        self._target = button
        if button is None:
            self.box.visible = False
            return
        self.label.set_text(button.tooltip)
        self.root.remove(self.box)
        self.root.add(self.box, **self._placement(button.rect))
        self.box.visible = True

    def _placement(self, rect):
        screen = self.root.rect
        if rect.x > screen.width / 2:
            horizontal = {"anchor_x": "right", "align_x": rect.right - screen.width}
        else:
            horizontal = {"anchor_x": "left", "align_x": rect.left}
        if rect.y > screen.height / 2:
            vertical = {"anchor_y": "top", "align_y": rect.bottom - px(GAP) - screen.height}
        else:
            vertical = {"anchor_y": "bottom", "align_y": rect.top + px(GAP)}
        return horizontal | vertical
