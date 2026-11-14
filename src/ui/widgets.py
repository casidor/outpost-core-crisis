from arcade.gui import UIAnchorLayout, UIBoxLayout, UIFlatButton, UILabel

from src.ui.theme import (
    BAR_COLOR,
    BORDER_COLOR,
    FONT_NAME,
    FONT_SIZE,
    PANEL_COLOR,
    TEXT_COLOR,
    button_style,
    selected_style,
)


class Blocker:
    pass


class Label(UILabel):
    def __init__(self, text="", color=TEXT_COLOR, size=FONT_SIZE, **kwargs):
        super().__init__(
            text=text, font_name=FONT_NAME, font_size=size, text_color=color, **kwargs
        )

    def set_text(self, text):
        if self.text != text:
            self.text = text


class Button(UIFlatButton):
    def __init__(
        self, text, on_click, width, height, style=None, tooltip=None, **kwargs
    ):
        self.tooltip = tooltip
        self._normal_style = style or button_style()
        self._selected_style = selected_style(self._normal_style)
        self._handler = on_click
        self._selected = False
        super().__init__(
            text=text, width=width, height=height, style=self._normal_style, **kwargs
        )

    def on_click(self, event):
        self._handler()

    @property
    def selected(self):
        return self._selected

    @selected.setter
    def selected(self, value):
        if self._selected == value:
            return
        self._selected = value
        self.style = self._selected_style if value else self._normal_style
        self.trigger_render()


class Panel(Blocker, UIBoxLayout):
    def __init__(self, children=(), space=4, padding=8, vertical=True, **kwargs):
        super().__init__(
            vertical=vertical, space_between=space, children=children, **kwargs
        )
        self.with_padding(all=padding)
        self.with_background(color=PANEL_COLOR)
        self.with_border(color=BORDER_COLOR, width=2)


class Bar(Blocker, UIAnchorLayout):
    def __init__(self, height, **kwargs):
        super().__init__(size_hint=(1, None), height=height, **kwargs)
        self.with_background(color=BAR_COLOR)
        self.with_border(color=BORDER_COLOR, width=2)
