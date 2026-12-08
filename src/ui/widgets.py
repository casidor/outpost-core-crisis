from collections.abc import Callable, Sequence
from typing import Any

import arcade
from arcade.gui import (
    UIAnchorLayout,
    UIBoxLayout,
    UILabel,
    UISlider,
    UISpace,
    UITextureButton,
    UIWidget,
)

from src.ui.graphics import ui_atlas
from src.ui.theme import (
    BAR_COLOR,
    DIVIDER_COLOR,
    FONT_NAME,
    FONT_SIZE,
    FONT_SIZE_BIG,
    GOLD,
    OUTLINE_COLOR,
    TEXT_COLOR,
    TITLE_FONT,
    WELL_COLOR,
    button_style,
    font_size,
    px,
    title_font_size,
    tx,
)

ICON_PADDING = 6
PANEL_PADDING = 12


class Blocker:
    pass


class Label(UILabel):
    font: tuple[str, ...] = FONT_NAME
    scale_font = staticmethod(font_size)

    def __init__(self, text="", color=TEXT_COLOR, size=FONT_SIZE, **kwargs):
        if "width" in kwargs:
            kwargs["width"] = px(kwargs["width"])
        super().__init__(
            text=text,
            font_name=self.font,
            font_size=self.scale_font(size),
            text_color=color,
            **kwargs,
        )

    def set_text(self, text):
        if self.text != text:
            self.text = text


class Title(Label):
    font = TITLE_FONT
    scale_font = staticmethod(title_font_size)

    def __init__(self, text="", color=TEXT_COLOR, size=FONT_SIZE_BIG, **kwargs):
        super().__init__(text, color, size, **kwargs)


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
        title=False,
        **kwargs,
    ):
        self.tooltip = tooltip
        self._handler = on_click
        self._selected = False
        self._accent = accent
        self.image = image
        super().__init__(
            text=text,
            width=px(width),
            height=px(height),
            texture=ui_atlas.button("normal"),
            texture_hovered=ui_atlas.button("hover"),
            texture_pressed=ui_atlas.button("press"),
            texture_disabled=ui_atlas.button("disabled"),
            style=button_style(size, title),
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
            x = px(ICON_PADDING)
        else:
            x = (self.content_width - width) // 2
        y = (self.content_height - height) // 2
        surface.draw_texture(x, y, width, height, self.image)


class Panel(Blocker, UIBoxLayout):
    def __init__(
        self, children=(), space=4, padding=PANEL_PADDING, vertical=True, accent=None, **kwargs
    ):
        super().__init__(
            vertical=vertical, space_between=px(space), children=children, **kwargs
        )
        self.with_padding(all=px(padding))
        self.with_background(texture=ui_atlas.panel(accent))


class Bar(Blocker, UIAnchorLayout):
    def __init__(self, height, **kwargs):
        super().__init__(size_hint=(1, None), height=px(height), **kwargs)
        self.with_background(color=BAR_COLOR)
        self.with_border(color=OUTLINE_COLOR, width=tx(2))


METER_STEPS = 100


def _quantize(value: float) -> float:
    return round(max(0.0, min(1.0, value)) * METER_STEPS) / METER_STEPS


class Meter(UIWidget):
    def __init__(self, width, height, color, value=0.0, **kwargs):
        super().__init__(width=px(width), height=px(height), **kwargs)
        self._color = color
        self._value = _quantize(value)
        self.with_background(texture=ui_atlas.well())

    @property
    def color(self):
        return self._color

    @color.setter
    def color(self, color):
        if color != self._color:
            self._color = color
            self.trigger_render()

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        value = _quantize(value)
        if value != self._value:
            self._value = value
            self.trigger_render()

    def do_render(self, surface):
        self.prepare_render(surface)
        inset = tx(2)
        inner = self.content_width - 2 * inset
        fill = round(inner * self._value)
        if fill >= 1:
            arcade.draw_lbwh_rectangle_filled(
                inset, inset, fill, self.content_height - 2 * inset, self._color
            )


class Portrait(UIWidget):
    def __init__(self, size, **kwargs):
        size = tx(size)
        super().__init__(width=size, height=size, **kwargs)
        self._texture = None
        self._color = None
        self.with_background(texture=ui_atlas.well())

    def show(self, texture, color):
        if texture is self._texture and color == self._color:
            return
        self._texture = texture
        self._color = color
        self.trigger_render()

    def do_render(self, surface):
        self.prepare_render(surface)
        inset = tx(4)
        size = self.content_width - 2 * inset
        if self._texture is not None:
            surface.draw_texture(inset, inset, size, size, self._texture)
        elif self._color is not None:
            arcade.draw_lbwh_rectangle_filled(inset, inset, size, size, self._color)


class Divider(UISpace):
    def __init__(self, width, height=2, **kwargs):
        super().__init__(width=px(width), height=px(height), **kwargs)
        self.with_background(color=DIVIDER_COLOR)


class Stepper(UIAnchorLayout):
    def __init__(
        self,
        options: Sequence[Any],
        format_value: Callable[[Any], str],
        on_change: Callable[[Any], None],
        width: int,
        height: int,
        value: Any = None,
    ):
        super().__init__(width=px(width), height=px(height), size_hint=None)
        self.options = list(options)
        self._format = format_value
        self._on_change = on_change
        self._index = 0
        self._override: str | None = None
        self.label = Label()
        self.down = Button("‹", lambda: self.step(-1), height, height)
        self.up = Button("›", lambda: self.step(1), height, height)
        self.add(self.down, anchor_x="left")
        self.add(self.label, anchor_x="center")
        self.add(self.up, anchor_x="right")
        self.set_value(self.options[0] if value is None else value)

    @property
    def value(self) -> Any:
        return self.options[self._index]

    def set_value(self, value: Any) -> None:
        if value in self.options:
            self._index = self.options.index(value)
        else:
            self._index = min(
                range(len(self.options)), key=lambda index: abs(self.options[index] - value)
            )
        self._override = None
        self._refresh()

    def show_text(self, text: str) -> None:
        self._override = text
        self._refresh()

    def step(self, delta: int) -> None:
        index = self._index + delta
        if not 0 <= index < len(self.options):
            return
        self._index = index
        self._override = None
        self._refresh()
        self._on_change(self.value)

    def _refresh(self) -> None:
        self.label.set_text(self._override or self._format(self.value))
        self.down.disabled = self._index == 0
        self.up.disabled = self._index == len(self.options) - 1


def fixed_cell(widget, width, anchor_x="left", height=None):
    height = px(height) if height else widget.height
    cell = UIAnchorLayout(width=px(width), height=height, size_hint=None)
    cell.add(widget, anchor_x=anchor_x)
    return cell


class Slider(UISlider):
    KNOB_WIDTH = 10
    KNOB_HEIGHT = 24
    TRACK_HEIGHT = 10

    def __init__(self, width, value=0, min_value=0, max_value=100, step=None, color=GOLD):
        super().__init__(
            value=value,
            min_value=min_value,
            max_value=max_value,
            step=step,
            width=px(width),
            height=tx(self.KNOB_HEIGHT),
        )
        self.color = color
        self._cursor_width = tx(self.KNOB_WIDTH) // 2

    def _render_track(self, surface):
        track = tx(self.TRACK_HEIGHT)
        inset = tx(2)
        bottom = (self.content_height - track) // 2
        width = self.content_width
        arcade.draw_lbwh_rectangle_filled(0, bottom, width, track, OUTLINE_COLOR)
        arcade.draw_lbwh_rectangle_filled(
            inset, bottom + inset, width - 2 * inset, track - 2 * inset, WELL_COLOR
        )
        fill = round(self._thumb_x - self.content_rect.left - inset)
        if fill > 0:
            arcade.draw_lbwh_rectangle_filled(
                inset, bottom + inset, fill, track - 2 * inset, self.color
            )

    def _render_steps(self, surface):
        pass

    def _render_thumb(self, surface):
        x = round(self._thumb_x - self.content_rect.left - self._cursor_width)
        y = (self.content_height - tx(self.KNOB_HEIGHT)) // 2
        rect = arcade.LBWH(x, y, tx(self.KNOB_WIDTH), tx(self.KNOB_HEIGHT))
        arcade.draw_texture_rect(ui_atlas.texture("knob"), rect, pixelated=True)
