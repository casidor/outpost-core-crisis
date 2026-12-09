from collections.abc import Callable, Iterable, Sequence
from typing import Any

import arcade
from arcade.gui import (
    Surface,
    UIAnchorLayout,
    UIBoxLayout,
    UILabel,
    UIOnClickEvent,
    UISlider,
    UISpace,
    UITextureButton,
    UIWidget,
)
from arcade.types import RGBOrA255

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
    """Marker mixin: clicks on a visible Blocker never reach the game field."""


class Label(UILabel):
    """Text in the UI font, sized by the current UI scale."""

    font: tuple[str, ...] = FONT_NAME
    scale_font = staticmethod(font_size)

    def __init__(
        self,
        text: str = "",
        color: RGBOrA255 = TEXT_COLOR,
        size: float = FONT_SIZE,
        **kwargs: Any,
    ) -> None:
        if "width" in kwargs:
            kwargs["width"] = px(kwargs["width"])
        super().__init__(
            text=text,
            font_name=self.font,
            font_size=self.scale_font(size),
            text_color=color,
            **kwargs,
        )

    def set_text(self, text: str) -> None:
        """Change the text only when it differs, so the label is not redrawn."""
        if self.text != text:
            self.text = text


class Title(Label):
    """Heading in the pixel font; its size snaps to the font's pixel grid."""

    font = TITLE_FONT
    scale_font = staticmethod(title_font_size)

    def __init__(
        self,
        text: str = "",
        color: RGBOrA255 = TEXT_COLOR,
        size: float = FONT_SIZE_BIG,
        **kwargs: Any,
    ) -> None:
        super().__init__(text, color, size, **kwargs)


class Button(UITextureButton):
    """Textured button that calls on_click; can be marked selected and carry an icon."""

    def __init__(
        self,
        text: str,
        on_click: Callable[[], None],
        width: float,
        height: float,
        tooltip: str | None = None,
        accent: str = "orange",
        image: arcade.Texture | None = None,
        size: float = FONT_SIZE,
        title: bool = False,
        **kwargs: Any,
    ) -> None:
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

    def on_click(self, event: UIOnClickEvent) -> None:
        self._handler()

    @property
    def selected(self) -> bool:
        return self._selected

    @selected.setter
    def selected(self, value: bool) -> None:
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

    def do_render(self, surface: Surface) -> None:
        super().do_render(surface)
        if self.image is None:
            return
        width, height = self.image.size
        x: float
        if self.text:
            x = px(ICON_PADDING)
        else:
            x = (self.content_width - width) // 2
        y = (self.content_height - height) // 2
        surface.draw_texture(x, y, width, height, self.image)


class Panel(Blocker, UIBoxLayout):
    """Box of widgets on a framed background; accent picks the frame colour."""

    def __init__(
        self,
        children: Iterable[UIWidget] = (),
        space: float = 4,
        padding: float = PANEL_PADDING,
        vertical: bool = True,
        accent: str | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            vertical=vertical, space_between=px(space), children=children, **kwargs
        )
        self.with_padding(all=px(padding))
        self.with_background(texture=ui_atlas.panel(accent))


class Bar(Blocker, UIAnchorLayout):
    """Full-width strip with a border, used for the top and bottom bars."""

    def __init__(self, height: float, **kwargs: Any) -> None:
        super().__init__(size_hint=(1, None), height=px(height), **kwargs)
        self.with_background(color=BAR_COLOR)
        self.with_border(color=OUTLINE_COLOR, width=tx(2))


METER_STEPS = 100
MARK_FILLED_COLOR = (15, 15, 25, 220)
MARK_EMPTY_COLOR = (120, 120, 140, 200)


def _quantize(value: float) -> float:
    return round(max(0.0, min(1.0, value)) * METER_STEPS) / METER_STEPS


class Meter(UIWidget):
    """Horizontal progress bar; value is 0..1, rounded to METER_STEPS steps.

    marks are 0..1 positions of thin dividers: dark over the fill, light over the rest.
    """

    def __init__(
        self,
        width: float,
        height: float,
        color: RGBOrA255,
        value: float = 0.0,
        marks: Sequence[float] = (),
        **kwargs: Any,
    ) -> None:
        super().__init__(width=px(width), height=px(height), **kwargs)
        self._color = color
        self._value = _quantize(value)
        self._marks = tuple(marks)
        self.with_background(texture=ui_atlas.well())

    @property
    def color(self) -> RGBOrA255:
        return self._color

    @color.setter
    def color(self, color: RGBOrA255) -> None:
        if color != self._color:
            self._color = color
            self.trigger_render()

    @property
    def value(self) -> float:
        return self._value

    @value.setter
    def value(self, value: float) -> None:
        value = _quantize(value)
        if value != self._value:
            self._value = value
            self.trigger_render()

    @property
    def marks(self) -> tuple[float, ...]:
        return self._marks

    @marks.setter
    def marks(self, marks: Sequence[float]) -> None:
        new_marks = tuple(marks)
        if new_marks != self._marks:
            self._marks = new_marks
            self.trigger_render()

    def do_render(self, surface: Surface) -> None:
        self.prepare_render(surface)
        inset = tx(2)
        inner = self.content_width - 2 * inset
        height = self.content_height - 2 * inset
        fill = round(inner * self._value)
        if fill >= 1:
            arcade.draw_lbwh_rectangle_filled(inset, inset, fill, height, self._color)
        for mark in self._marks:
            x = inset + round(inner * mark)
            color = MARK_FILLED_COLOR if mark <= self._value else MARK_EMPTY_COLOR
            arcade.draw_lbwh_rectangle_filled(x, inset, tx(1), height, color)


class Portrait(UIWidget):
    """Square well that shows a texture, or a plain colour when there is none."""

    def __init__(self, size: int, **kwargs: Any) -> None:
        size = tx(size)
        super().__init__(width=size, height=size, **kwargs)
        self._texture: arcade.Texture | None = None
        self._color: RGBOrA255 | None = None
        self.with_background(texture=ui_atlas.well())

    def show(self, texture: arcade.Texture | None, color: RGBOrA255 | None) -> None:
        """Show a texture, or the colour if texture is None; redraws only on change."""
        if texture is self._texture and color == self._color:
            return
        self._texture = texture
        self._color = color
        self.trigger_render()

    def do_render(self, surface: Surface) -> None:
        self.prepare_render(surface)
        inset = tx(4)
        size = self.content_width - 2 * inset
        if self._texture is not None:
            surface.draw_texture(inset, inset, size, size, self._texture)
        elif self._color is not None:
            arcade.draw_lbwh_rectangle_filled(inset, inset, size, size, self._color)


class Divider(UISpace):
    """Thin horizontal line between groups of widgets."""

    def __init__(self, width: float, height: float = 2, **kwargs: Any) -> None:
        super().__init__(width=px(width), height=px(height), **kwargs)
        self.with_background(color=DIVIDER_COLOR)


class Stepper(UIAnchorLayout):
    """Value picker with ‹ and › buttons that steps through a fixed list of options."""

    def __init__(
        self,
        options: Sequence[Any],
        format_value: Callable[[Any], str],
        on_change: Callable[[Any], None],
        width: int,
        height: int,
        value: Any = None,
    ) -> None:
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
        """Select value, or the nearest option when it is not in the list."""
        if value in self.options:
            self._index = self.options.index(value)
        else:
            self._index = min(
                range(len(self.options)), key=lambda index: abs(self.options[index] - value)
            )
        self._override = None
        self._refresh()

    def show_text(self, text: str) -> None:
        """Show custom text instead of the value until the value changes."""
        self._override = text
        self._refresh()

    def step(self, delta: int) -> None:
        """Move delta options left or right and report the new value."""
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


def fixed_cell(
    widget: UIWidget, width: float, anchor_x: str = "left", height: float | None = None
) -> UIAnchorLayout:
    """Wrap widget in a cell of fixed width (and height), so table columns line up."""
    height = px(height) if height else widget.height
    cell = UIAnchorLayout(width=px(width), height=height, size_hint=None)
    cell.add(widget, anchor_x=anchor_x)
    return cell


class Slider(UISlider):
    """Pixel-art slider: filled track in color and a textured knob."""

    KNOB_WIDTH = 10
    KNOB_HEIGHT = 24
    TRACK_HEIGHT = 10

    def __init__(
        self,
        width: float,
        value: float = 0,
        min_value: float = 0,
        max_value: float = 100,
        step: float | None = None,
        color: RGBOrA255 = GOLD,
    ) -> None:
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

    def _render_track(self, surface: Surface) -> None:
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

    def _render_steps(self, surface: Surface) -> None:
        pass

    def _render_thumb(self, surface: Surface) -> None:
        x = round(self._thumb_x - self.content_rect.left - self._cursor_width)
        y = (self.content_height - tx(self.KNOB_HEIGHT)) // 2
        rect = arcade.LBWH(x, y, tx(self.KNOB_WIDTH), tx(self.KNOB_HEIGHT))
        arcade.draw_texture_rect(ui_atlas.texture("knob"), rect, pixelated=True)
