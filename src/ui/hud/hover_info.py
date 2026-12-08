"""Small box next to the cursor with details of the hovered cell."""

from typing import Any

from arcade.gui import UIAnchorLayout, UIBoxLayout

from src.ui.graphics import ui_atlas
from src.ui.theme import px
from src.ui.widgets import Label

PADDING = 10
SPACE = 2
OFFSET = 16


class HoverInfo:
    """Shows lines of text near the mouse; hidden when there is nothing to say."""

    def __init__(self) -> None:
        self.box = UIBoxLayout(vertical=True, space_between=px(SPACE), align="left")
        self.box.with_padding(all=px(PADDING))
        self.box.with_background(texture=ui_atlas.panel(None))
        self.box.visible = False
        self.root = UIAnchorLayout()
        self.root.add(self.box)
        self._lines: list[str] = []
        self._position: tuple[float, float] | None = None

    def update(self, lines: list[str], position: tuple[float, float] | None) -> None:
        """Show lines near the mouse; labels are rebuilt only when lines change."""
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

    def _placement(self, x: float, y: float) -> dict[str, Any]:
        screen = self.root.rect
        offset = px(OFFSET)
        if x > screen.width / 2:
            horizontal = {"anchor_x": "right", "align_x": x - offset - screen.width}
        else:
            horizontal = {"anchor_x": "left", "align_x": x + offset}
        if y > screen.height / 2:
            vertical = {"anchor_y": "top", "align_y": y - offset - screen.height}
        else:
            vertical = {"anchor_y": "bottom", "align_y": y + offset}
        return horizontal | vertical
