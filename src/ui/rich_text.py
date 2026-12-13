"""Scrollable text with a tiny markup: headings, bullets, bold, keys and dim lines.

Markup, one paragraph per line:
    ## Heading      gold bold heading with space above
    ### Name        blue bold subheading, e.g. a building name
    - item          bullet with a hanging indent
    = text          dim line, e.g. stats under a name
    (empty line)    small gap
Inline: **bold** and `key` (accent colour, for keys and hotkeys).
"""

import re
from typing import Any

from arcade.gui import UITextArea
from arcade.types import Color
from pyglet.text.document import FormattedDocument

from src.ui.graphics import ui_atlas
from src.ui.theme import (
    BLUE,
    DIM_TEXT_COLOR,
    FONT_NAME,
    FONT_SIZE,
    GOLD,
    ORANGE,
    TEXT_COLOR,
    font_size,
    px,
)

HEADING_SIZE = FONT_SIZE + 2
HEADING_SPACE = 10
BULLET = "•  "
BULLET_INDENT = 14
PADDING = 12

INLINE = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def _style(color: Color, bold: bool = False, size: float = FONT_SIZE) -> dict[str, Any]:
    return {
        "font_name": FONT_NAME,
        "font_size": font_size(size),
        "color": tuple(color),
        "bold": bold,
    }


class RichText(UITextArea):
    """Read-only text area that shows markup; scrolls with the mouse wheel."""

    def __init__(self, width: float, height: float) -> None:
        super().__init__(width=px(width), height=px(height), font_size=font_size(FONT_SIZE))
        self.with_padding(all=px(PADDING))
        self.with_background(texture=ui_atlas.well())

    def show(self, markup: str) -> None:
        """Replace the text with markup and scroll back to the top."""
        self.doc = self._build(markup)
        self.layout.document = self.doc
        self.layout.view_y = 0
        self.trigger_full_render()

    def _build(self, markup: str) -> FormattedDocument:
        doc = FormattedDocument()
        lines = markup.strip("\n").split("\n")
        for index, line in enumerate(lines):
            start = len(doc.text)
            paragraph: dict[str, Any] = {"margin_left": 0, "indent": 0, "margin_top": 0}
            if line.startswith("## "):
                if index > 0:
                    paragraph["margin_top"] = px(HEADING_SPACE)
                doc.insert_text(start, line[3:], _style(GOLD, bold=True, size=HEADING_SIZE))
            elif line.startswith("### "):
                doc.insert_text(start, line[4:], _style(BLUE, bold=True))
            elif line.startswith("= "):
                self._insert_inline(doc, line[2:], DIM_TEXT_COLOR)
            elif line.startswith("- "):
                paragraph["margin_left"] = px(BULLET_INDENT)
                paragraph["indent"] = -px(BULLET_INDENT)
                doc.insert_text(start, BULLET, _style(DIM_TEXT_COLOR))
                self._insert_inline(doc, line[2:], TEXT_COLOR)
            else:
                self._insert_inline(doc, line, TEXT_COLOR)
            if index < len(lines) - 1:
                doc.insert_text(len(doc.text), "\n", _style(TEXT_COLOR))
            doc.set_paragraph_style(start, len(doc.text), paragraph)
        return doc

    @staticmethod
    def _insert_inline(doc: FormattedDocument, text: str, color: Color) -> None:
        for part in INLINE.split(text):
            if not part:
                continue
            if part.startswith("**"):
                style = _style(TEXT_COLOR, bold=True)
                part = part[2:-2]
            elif part.startswith("`"):
                style = _style(ORANGE, bold=True)
                part = part[1:-1]
            else:
                style = _style(color)
            doc.insert_text(len(doc.text), part, style)
