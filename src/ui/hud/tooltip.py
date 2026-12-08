"""Tooltip for the hovered button, placed beside it towards the screen centre."""

from typing import Any

from arcade.gui import UIAnchorLayout, UIBoxLayout
from arcade.types import Rect

from src.ui.graphics import ui_atlas
from src.ui.theme import px
from src.ui.widgets import Button, Label

PADDING = 10
GAP = 4


class Tooltip:
    """One shared tooltip box, moved to whichever button is hovered."""

    def __init__(self) -> None:
        self.label = Label(" ")
        self.box = UIBoxLayout(children=[self.label])
        self.box.with_padding(all=px(PADDING))
        self.box.with_background(texture=ui_atlas.panel(None))
        self.box.visible = False
        self.root = UIAnchorLayout()
        self.root.add(self.box)
        self._target: Button | None = None

    def update(self, button: Button | None) -> None:
        """Show the tooltip of button, or hide it for None; no-op if unchanged."""
        if button is self._target:
            return
        self._target = button
        if button is None:
            self.box.visible = False
            return
        self.label.set_text(button.tooltip or "")
        self.root.remove(self.box)
        self.root.add(self.box, **self._placement(button.rect))
        self.box.visible = True

    def _placement(self, rect: Rect) -> dict[str, Any]:
        """Anchor arguments that keep the box on screen, on the inner side of rect."""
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
