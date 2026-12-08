"""Settings menu: music, volume, FPS counter and UI scale; changes are saved at once."""

from collections.abc import Callable

from arcade.gui import UIAnchorLayout, UIOnChangeEvent

from src.audio.music import Music
from src.settings import Settings
from src.ui.theme import FONT_SIZE_BIG, UI_SCALES
from src.ui.widgets import Button, Label, Panel, Slider, Stepper, Title

BUTTON_WIDTH = 260
BUTTON_HEIGHT = 44
VOLUME_STEPS = 100


def on_off(value: bool) -> str:
    return "так" if value else "ні"


def scale_text(scale: float) -> str:
    return f"Масштаб UI: {scale:g}×"


def volume_text(volume: float) -> str:
    return f"Гучність: {round(volume * VOLUME_STEPS)}%"


class SettingsMenu:
    """Panel that edits Settings and Music directly; on_ui_scale rebuilds the UI."""

    def __init__(
        self,
        settings: Settings,
        music: Music,
        on_back: Callable[[], None],
        on_ui_scale: Callable[[float], None],
    ) -> None:
        self.settings = settings
        self.music = music
        self._on_ui_scale = on_ui_scale

        self.music_button = Button("", self._toggle_music, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.volume_label = Label(volume_text(music.volume))
        self.volume_slider = Slider(BUTTON_WIDTH, music.volume * VOLUME_STEPS, 0, VOLUME_STEPS)
        self.volume_slider.event("on_change")(self._change_volume)
        self.fps_button = Button("", self._toggle_fps, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.scale_stepper = Stepper(
            UI_SCALES, scale_text, self._set_scale, BUTTON_WIDTH, BUTTON_HEIGHT, settings.ui_scale
        )
        back_button = Button("Назад", on_back, BUTTON_WIDTH, BUTTON_HEIGHT)

        self.panel = Panel(
            [
                Title("Налаштування", size=FONT_SIZE_BIG),
                self.music_button,
                self.volume_label,
                self.volume_slider,
                self.fps_button,
                self.scale_stepper,
                back_button,
            ],
            space=14,
            padding=30,
        )
        self.panel.visible = False

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="center", anchor_y="center")
        self.refresh()

    @property
    def visible(self) -> bool:
        return bool(self.panel.visible)

    @visible.setter
    def visible(self, value: bool) -> None:
        if value:
            self.refresh()
        self.panel.visible = value

    def refresh(self) -> None:
        """Show current values; called on open, since settings may change elsewhere."""
        self.music_button.text = f"Музика: {on_off(self.music.enabled)}"
        self.volume_label.set_text(volume_text(self.music.volume))
        self.volume_slider.value = self.music.volume * VOLUME_STEPS
        self.fps_button.text = f"FPS: {on_off(self.settings.show_fps)}"
        self.scale_stepper.set_value(self.settings.ui_scale)

    def _toggle_music(self) -> None:
        self.music.toggle()
        self.refresh()

    def _change_volume(self, event: UIOnChangeEvent) -> None:
        self.music.set_volume(event.new_value / VOLUME_STEPS)
        self.volume_label.set_text(volume_text(self.music.volume))

    def _toggle_fps(self) -> None:
        self.settings.show_fps = not self.settings.show_fps
        self.settings.save()
        self.refresh()

    def _set_scale(self, scale: float) -> None:
        self.settings.ui_scale = scale
        self.settings.save()
        self._on_ui_scale(scale)
