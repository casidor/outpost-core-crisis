"""Yes/No confirmation dialog."""

from collections.abc import Callable

from arcade.gui import UIBoxLayout

from src.ui.theme import FONT_SIZE_BIG, px
from src.ui.widgets import Button, Label, Panel, Title

BUTTON_WIDTH = 120
BUTTON_HEIGHT = 40
TITLE_SIZE = FONT_SIZE_BIG // 2

Action = Callable[[], None]


class ConfirmDialog:
    """Asks "Are you sure?"; on_yes runs on Yes, on_close after either answer."""

    def __init__(self) -> None:
        self._on_yes: Action | None = None
        self._on_close: Action | None = None
        self.message = Label("")
        buttons = UIBoxLayout(
            vertical=False,
            space_between=px(16),
            children=[
                Button("Так", self._yes, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Ні", self.close, BUTTON_WIDTH, BUTTON_HEIGHT),
            ],
        )
        self.panel = Panel(
            [Title("Ви впевнені?", size=TITLE_SIZE), self.message, buttons],
            space=14,
            padding=30,
        )
        self.panel.visible = False

    @property
    def visible(self) -> bool:
        return bool(self.panel.visible)

    def show(self, message: str, on_yes: Action, on_close: Action | None = None) -> None:
        self.message.set_text(message)
        self._on_yes = on_yes
        self._on_close = on_close
        self.panel.visible = True

    def close(self) -> None:
        on_close = self._on_close
        self._on_yes = None
        self._on_close = None
        self.panel.visible = False
        if on_close is not None:
            on_close()

    def _yes(self) -> None:
        if self._on_yes is not None:
            self._on_yes()
        self.close()
