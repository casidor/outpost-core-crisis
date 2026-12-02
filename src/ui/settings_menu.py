from arcade.gui import UIAnchorLayout

from src.ui.theme import FONT_SIZE_BIG, UI_SCALES, px
from src.ui.widgets import Button, Label, Panel, Slider, Title

BUTTON_WIDTH = 260
BUTTON_HEIGHT = 44
VOLUME_STEPS = 100
STEP_SIZE = BUTTON_HEIGHT


def on_off(value):
    return "так" if value else "ні"


def scale_text(scale):
    return f"Масштаб UI: {scale:g}×"


def scale_index(scale):
    return min(range(len(UI_SCALES)), key=lambda index: abs(UI_SCALES[index] - scale))


def volume_text(volume):
    return f"Гучність: {round(volume * VOLUME_STEPS)}%"


class SettingsMenu:
    def __init__(self, settings, music, on_back, on_ui_scale):
        self.settings = settings
        self.music = music
        self._on_ui_scale = on_ui_scale

        self.music_button = Button("", self._toggle_music, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.volume_label = Label(volume_text(music.volume))
        self.volume_slider = Slider(BUTTON_WIDTH, music.volume * VOLUME_STEPS, 0, VOLUME_STEPS)
        self.volume_slider.event("on_change")(self._change_volume)
        self.fps_button = Button("", self._toggle_fps, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.scale_label = Label(scale_text(settings.ui_scale))
        self.scale_down = Button("‹", lambda: self._step_scale(-1), STEP_SIZE, STEP_SIZE)
        self.scale_up = Button("›", lambda: self._step_scale(1), STEP_SIZE, STEP_SIZE)
        scale_row = UIAnchorLayout(width=px(BUTTON_WIDTH), height=px(STEP_SIZE), size_hint=None)
        scale_row.add(self.scale_down, anchor_x="left")
        scale_row.add(self.scale_label, anchor_x="center")
        scale_row.add(self.scale_up, anchor_x="right")
        back_button = Button("Назад", on_back, BUTTON_WIDTH, BUTTON_HEIGHT)

        self.panel = Panel(
            [
                Title("Налаштування", size=FONT_SIZE_BIG),
                self.music_button,
                self.volume_label,
                self.volume_slider,
                self.fps_button,
                scale_row,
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
        index = scale_index(self.settings.ui_scale)
        self.scale_label.set_text(scale_text(UI_SCALES[index]))
        self.scale_down.disabled = index == 0
        self.scale_up.disabled = index == len(UI_SCALES) - 1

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

    def _step_scale(self, delta):
        index = scale_index(self.settings.ui_scale) + delta
        if not 0 <= index < len(UI_SCALES):
            return
        self.settings.ui_scale = UI_SCALES[index]
        self.settings.save()
        self._on_ui_scale(self.settings.ui_scale)
        self.refresh()
