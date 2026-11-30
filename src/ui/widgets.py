import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UILabel, UITextureButton, UIWidget

from src.ui import ui_atlas
from src.ui.theme import (
    BAR_COLOR,
    FONT_NAME,
    FONT_SIZE,
    OUTLINE_COLOR,
    TEXT_COLOR,
    button_style,
)

ICON_PADDING = 6
PANEL_PADDING = 12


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


class Button(UITextureButton):
    def __init__(
        self,
        text,
        on_click,
        width,
        height,
        tooltip=None,
        accent="orange",
        image=None,
        size=FONT_SIZE,
        **kwargs,
    ):
        self.tooltip = tooltip
        self._handler = on_click
        self._selected = False
        self._accent = accent
        self.image = image
        super().__init__(
            text=text,
            width=width,
            height=height,
            texture=ui_atlas.button("normal"),
            texture_hovered=ui_atlas.button("hover"),
            texture_pressed=ui_atlas.button("press"),
            texture_disabled=ui_atlas.button("disabled"),
            style=button_style(size),
            **kwargs,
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
        if value:
            selected = ui_atlas.button(f"selected_{self._accent}")
            self._textures["normal"] = selected
            self._textures["hover"] = selected
        else:
            self._textures["normal"] = ui_atlas.button("normal")
            self._textures["hover"] = ui_atlas.button("hover")
        self.trigger_render()

    def do_render(self, surface):
        super().do_render(surface)
        if self.image is None:
            return
        width, height = self.image.size
        if self.text:
            x = ICON_PADDING
        else:
            x = (self.content_width - width) / 2
        y = (self.content_height - height) / 2
        surface.draw_texture(x, y, width, height, self.image)


class Panel(Blocker, UIBoxLayout):
    def __init__(
        self, children=(), space=4, padding=PANEL_PADDING, vertical=True, accent=None, **kwargs
    ):
        super().__init__(
            vertical=vertical, space_between=space, children=children, **kwargs
        )
        self.with_padding(all=padding)
        self.with_background(texture=ui_atlas.panel(accent))


class Bar(Blocker, UIAnchorLayout):
    def __init__(self, height, **kwargs):
        super().__init__(size_hint=(1, None), height=height, **kwargs)
        self.with_background(color=BAR_COLOR)
        self.with_border(color=OUTLINE_COLOR, width=2)


class Meter(UIWidget):
    def __init__(self, width, height, color, value=0.0, **kwargs):
        super().__init__(width=width, height=height, **kwargs)
        self.color = color
        self._value = value
        self.with_background(texture=ui_atlas.well())

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        value = max(0.0, min(1.0, value))
        if value != self._value:
            self._value = value
            self.trigger_render()

    def do_render(self, surface):
        self.prepare_render(surface)
        inner = self.content_width - 4
        fill = inner * self._value
        if fill >= 1:
            arcade.draw_lbwh_rectangle_filled(2, 2, fill, self.content_height - 4, self.color)
