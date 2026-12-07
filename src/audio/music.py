"""Background music."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import arcade
from pyglet.media import Player

if TYPE_CHECKING:
    from src.settings import Settings

MUSIC_DIR = Path(__file__).resolve().parents[2] / "assets" / "music"
DEFAULT_TRACK = MUSIC_DIR / "ambient.wav"


class Music:
    """Looping background track controlled by the saved settings."""

    def __init__(self, settings: Settings, track: Path = DEFAULT_TRACK) -> None:
        self.settings = settings
        self._sound = arcade.load_sound(track)
        self._player: Player | None = None

    @property
    def enabled(self) -> bool:
        return self.settings.music_enabled

    @property
    def volume(self) -> float:
        return self.settings.music_volume

    def start(self) -> None:
        """Start the loop once; it stays paused if music is turned off."""
        if self._player is None:
            self._player = self._sound.play(volume=self.volume, loop=True)
        if not self.enabled:
            self._player.pause()

    def toggle(self) -> bool:
        """Turn music on or off, save the setting and return the new state."""
        self.settings.music_enabled = not self.settings.music_enabled
        if self._player is not None:
            if self.enabled:
                self._player.play()
            else:
                self._player.pause()
        self.settings.save()
        return self.enabled

    def set_volume(self, volume: float) -> None:
        """Set volume clamped to 0..1 and save it."""
        self.settings.music_volume = max(0.0, min(1.0, volume))
        if self._player is not None:
            self._player.volume = self.volume
        self.settings.save()
