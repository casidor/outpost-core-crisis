"""Modal message for errors the player must not miss; closed with a single OK."""

from collections.abc import Callable

from src.ui.menus.confirm_dialog import BUTTON_HEIGHT, BUTTON_WIDTH, TITLE_SIZE
from src.ui.widgets import Button, Label, Panel, Title

Action = Callable[[], None]


class ErrorDialog:
    """Like ConfirmDialog, but with one button: the player only acknowledges."""

    def __init__(self) -> None:
        self._on_close: Action | None = None
        self.message = Label("")
        self.panel = Panel(
            [
                Title("Помилка", size=TITLE_SIZE),
                self.message,
                Button("OK", self.close, BUTTON_WIDTH, BUTTON_HEIGHT),
            ],
            space=14,
            padding=30,
        )
        self.panel.visible = False

    @property
    def visible(self) -> bool:
        return bool(self.panel.visible)

    def show(self, message: str, on_close: Action | None = None) -> None:
        self.message.set_text(message)
        self._on_close = on_close
        self.panel.visible = True

    def close(self) -> None:
        on_close = self._on_close
        self._on_close = None
        self.panel.visible = False
        if on_close is not None:
            on_close()
