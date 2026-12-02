from collections.abc import Iterator

from arcade.gui import UIManager, UIWidget


class LazyUIManager(UIManager):
    _pixelated = True

    def __init__(self) -> None:
        super().__init__()
        self._resized = True

    def on_resize(self, width: int, height: int) -> None:
        super().on_resize(width, height)
        self._resized = True

    def execute_layout(self) -> None:
        if self._resized or self._requires_render or self._widgets_changed():
            self._resized = False
            super().execute_layout()

    def _widgets_changed(self) -> bool:
        return any(
            widget._requires_render
            for layer in self.children.values()
            for root in layer
            for widget in _visible(root)
        )


def _visible(widget: UIWidget) -> Iterator[UIWidget]:
    if not widget.visible:
        return
    yield widget
    for child in widget.children:
        yield from _visible(child)
