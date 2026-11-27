from arcade.gui import UIAnchorLayout, UISlider

from src.ui.theme import FONT_SIZE_BIG, slider_style
from src.ui.widgets import Button, Label, Panel

BUTTON_WIDTH = 260
BUTTON_HEIGHT = 44
SLIDER_HEIGHT = 24
VOLUME_STEPS = 100


def on_off(value):
    return "так" if value else "ні"


def volume_text(volume):
    return f"Гучність: {round(volume * VOLUME_STEPS)}%"


class SettingsMenu:
    def __init__(self, settings, music, on_back):
        self.settings = settings
        self.music = music

        self.music_button = Button("", self._toggle_music, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.volume_label = Label(volume_text(music.volume))
        self.volume_slider = UISlider(
            value=music.volume * VOLUME_STEPS,
            min_value=0,
            max_value=VOLUME_STEPS,
            width=BUTTON_WIDTH,
            height=SLIDER_HEIGHT,
            style=slider_style(),
        )
        self.volume_slider.event("on_change")(self._change_volume)
        self.fps_button = Button("", self._toggle_fps, BUTTON_WIDTH, BUTTON_HEIGHT)
        back_button = Button("Назад", on_back, BUTTON_WIDTH, BUTTON_HEIGHT)

        self.panel = Panel(
            [
                Label("Налаштування", size=FONT_SIZE_BIG),
                self.music_button,
                self.volume_label,
                self.volume_slider,
                self.fps_button,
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
    def visible(self):
        return self.panel.visible

    @visible.setter
    def visible(self, value):
        if value:
            self.refresh()
        self.panel.visible = value

    def refresh(self):
        self.music_button.text = f"Музика: {on_off(self.music.enabled)}"
        self.volume_label.set_text(volume_text(self.music.volume))
        self.volume_slider.value = self.music.volume * VOLUME_STEPS
        self.fps_button.text = f"FPS: {on_off(self.settings.show_fps)}"

    def _toggle_music(self):
        self.music.toggle()
        self.refresh()

    def _change_volume(self, event):
        self.music.set_volume(event.new_value / VOLUME_STEPS)
        self.volume_label.set_text(volume_text(self.music.volume))

    def _toggle_fps(self):
        self.settings.show_fps = not self.settings.show_fps
        self.settings.save()
        self.refresh()
