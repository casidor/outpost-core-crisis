from pathlib import Path

import arcade

MUSIC_DIR = Path(__file__).resolve().parents[2] / "assets" / "music"
DEFAULT_TRACK = MUSIC_DIR / "ambient.wav"


class Music:
    def __init__(self, settings, track=DEFAULT_TRACK):
        self.settings = settings
        self._sound = arcade.load_sound(track)
        self._player = None

    @property
    def enabled(self):
        return self.settings.music_enabled

    @property
    def volume(self):
        return self.settings.music_volume

    def start(self):
        if self._player is None:
            self._player = self._sound.play(volume=self.volume, loop=True)
        if not self.enabled:
            self._player.pause()

    def toggle(self):
        self.settings.music_enabled = not self.settings.music_enabled
        if self._player is not None:
            if self.enabled:
                self._player.play()
            else:
                self._player.pause()
        self.settings.save()
        return self.enabled

    def set_volume(self, volume):
        self.settings.music_volume = max(0.0, min(1.0, volume))
        if self._player is not None:
            self._player.volume = self.volume
        self.settings.save()
