"""New game menu: map type, difficulty, fine-tuning, seed and a live map preview."""

import random
from collections.abc import Callable, Sequence
from dataclasses import replace
from functools import partial
from typing import Any

import arcade
from arcade.gui import (
    UIAnchorLayout,
    UIBoxLayout,
    UIImage,
    UIInputText,
    UIOnChangeEvent,
    UIWidget,
)
from arcade.gui.widgets.text import UIInputTextStyle

from src.ui.names import difficulty_name, map_type_name
from src.ui.theme import (
    ACCENT_COLOR,
    DIM_TEXT_COLOR,
    DIVIDER_COLOR,
    FONT_NAME,
    FONT_SIZE,
    FONT_SIZE_BIG,
    ORANGE,
    TEXT_COLOR,
    WELL_COLOR,
    font_size,
    px,
    tx,
)
from src.ui.views.map_preview import CELL, preview_texture
from src.ui.widgets import Button, Label, Panel, Stepper, Title, fixed_cell
from src.world.config import DIFFICULTIES, MAP_TYPES, WorldConfig, make_config
from src.world.world import FIELD_HEIGHT, FIELD_WIDTH, build_world

CUSTOM = "custom"
SEED_LIMIT = 2**32
SEED_DIGITS = 10
LABEL_WIDTH = 130
STEPPER_WIDTH = 230
ROW_HEIGHT = 32
ROW_SPACE = 6
SEED_WIDTH = 170
RANDOM_WIDTH = 120
BUTTON_WIDTH = 180
BUTTON_HEIGHT = 44
COLUMN_SPACE = 24
WARNING_TEXT = "Власні налаштування: баланс не гарантується"


def multiplier(value: float) -> str:
    return f"×{value:g}"


DETAILS = (
    ("deposit_count", "Родовища", (0.5, 0.75, 1.0, 1.5, 2.0), multiplier),
    ("deposit_amount", "Запас руди", (0.5, 0.8, 1.0, 1.3, 1.5, 2.0), multiplier),
    ("threat", "Загроза", (0.5, 0.7, 1.0, 1.4, 2.0), multiplier),
    ("max_cores", "Ядер макс.", (1, 2, 3, 4, 5), str),
)


def random_seed() -> int:
    return random.randrange(SEED_LIMIT)


def difficulty_of(config: WorldConfig) -> str:
    """Preset whose values the config matches exactly, else "custom"."""
    for key, values in DIFFICULTIES.items():
        same = all(getattr(config, field) == value for field, value in values.items())
        if same and config.deposit_count == 1.0:
            return key
    return CUSTOM


def seed_style() -> dict[str, UIInputTextStyle]:
    style = UIInputText.UIStyle
    normal = style(bg=WELL_COLOR, border=DIVIDER_COLOR, border_width=tx(2))
    return {
        "normal": normal,
        "hover": replace(normal, border=ACCENT_COLOR),
        "press": replace(normal, border=ACCENT_COLOR),
        "disabled": normal,
        "invalid": replace(normal, border=ORANGE),
    }


def labeled(text: str, widget: UIWidget) -> UIBoxLayout:
    return UIBoxLayout(
        vertical=False,
        children=[fixed_cell(Label(text), LABEL_WIDTH, height=ROW_HEIGHT), widget],
    )


class NewGameMenu:
    """Builds a WorldConfig and seed; on_start receives them when the player starts.

    Changing a detail by hand switches the difficulty to "custom"; picking a
    preset resets the details. The preview regenerates the map on every change
    that affects its layout.
    """

    def __init__(
        self, on_start: Callable[[WorldConfig, int], None], on_back: Callable[[], None]
    ) -> None:
        self._on_start = on_start
        self.config = make_config()
        self.seed = random_seed()

        self.map_stepper = self._stepper(
            list(MAP_TYPES), map_type_name, self._set_map_type, self.config.map_type
        )
        self.difficulty_stepper = self._stepper(
            list(DIFFICULTIES), difficulty_name, self._set_difficulty, self.config.difficulty
        )
        self.detail_steppers = {
            field: self._stepper(
                options, format_value, partial(self._set_detail, field), getattr(self.config, field)
            )
            for field, _, options, format_value in DETAILS
        }
        self.warning = Label(" ", color=ORANGE)

        self.preview = UIImage(
            texture=self._preview_texture(),
            width=tx(FIELD_WIDTH * CELL),
            height=tx(FIELD_HEIGHT * CELL),
        )
        self.seed_input = UIInputText(
            width=px(SEED_WIDTH),
            height=px(ROW_HEIGHT),
            text=str(self.seed),
            font_name=FONT_NAME,
            font_size=font_size(FONT_SIZE),
            text_color=TEXT_COLOR,
            caret_color=TEXT_COLOR,
            style=seed_style(),
        )
        self.seed_input.layout.content_valign = "center"
        self.seed_input.with_padding(left=px(6), right=px(6))
        self.seed_input.event("on_change")(self._seed_changed)

        settings = UIBoxLayout(
            vertical=True,
            align="left",
            space_between=px(ROW_SPACE),
            children=[
                labeled("Тип карти", self.map_stepper),
                labeled("Складність", self.difficulty_stepper),
                Label("Детально", color=DIM_TEXT_COLOR),
                *(
                    labeled(label, self.detail_steppers[field])
                    for field, label, _, _ in DETAILS
                ),
                self.warning,
            ],
        )
        seed_row = UIBoxLayout(
            vertical=False,
            space_between=px(ROW_SPACE),
            children=[
                Label("Seed"),
                self.seed_input,
                Button("Випадково", self._randomize_seed, RANDOM_WIDTH, ROW_HEIGHT),
            ],
        )
        map_column = UIBoxLayout(
            vertical=True, space_between=px(ROW_SPACE), children=[self.preview, seed_row]
        )
        body = UIBoxLayout(
            vertical=False,
            align="top",
            space_between=px(COLUMN_SPACE),
            children=[settings, map_column],
        )
        buttons = UIBoxLayout(
            vertical=False,
            space_between=px(COLUMN_SPACE),
            children=[
                Button("Назад", on_back, BUTTON_WIDTH, BUTTON_HEIGHT),
                Button("Створити", self._start, BUTTON_WIDTH, BUTTON_HEIGHT),
            ],
        )
        self.panel = Panel(
            [Title("Нова гра", size=FONT_SIZE_BIG), body, buttons], space=14, padding=30
        )
        self.panel.visible = False

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="center", anchor_y="center")

    @staticmethod
    def _stepper(
        options: Sequence[Any],
        format_value: Callable[[Any], str],
        on_change: Callable[[Any], None],
        value: Any,
    ) -> Stepper:
        return Stepper(options, format_value, on_change, STEPPER_WIDTH, ROW_HEIGHT, value)

    @property
    def visible(self) -> bool:
        return bool(self.panel.visible)

    @visible.setter
    def visible(self, value: bool) -> None:
        if value:
            self.seed_input.text = str(random_seed())
        self.panel.visible = value

    def _set_map_type(self, map_type: str) -> None:
        self.config = replace(self.config, map_type=map_type, rock_fill=MAP_TYPES[map_type])
        self._refresh_preview()

    def _set_difficulty(self, difficulty: str) -> None:
        self.config = replace(
            self.config, difficulty=difficulty, deposit_count=1.0, **DIFFICULTIES[difficulty]
        )
        for field, stepper in self.detail_steppers.items():
            stepper.set_value(getattr(self.config, field))
        self._show_difficulty()
        self._refresh_preview()

    def _set_detail(self, field: str, value: Any) -> None:
        """Set one WorldConfig field by name; value is float or int, as in DETAILS."""
        self.config = replace(self.config, **{field: value})
        self.config = replace(self.config, difficulty=difficulty_of(self.config))
        self._show_difficulty()
        if field == "deposit_count":
            self._refresh_preview()

    def _show_difficulty(self) -> None:
        if self.config.difficulty == CUSTOM:
            self.difficulty_stepper.show_text(difficulty_name(CUSTOM))
            self.warning.set_text(WARNING_TEXT)
        else:
            self.difficulty_stepper.set_value(self.config.difficulty)
            self.warning.set_text(" ")

    def _seed_changed(self, event: UIOnChangeEvent) -> None:
        """Keep only digits (at most SEED_DIGITS) and regenerate the preview."""
        text = self.seed_input.text
        digits = "".join(char for char in text if char.isdigit())[:SEED_DIGITS]
        if digits != text:
            self.seed_input.text = digits
            self.seed_input.caret.position = len(digits)
            return
        if digits:
            self.seed = int(digits)
            self._refresh_preview()

    def _randomize_seed(self) -> None:
        self.seed_input.text = str(random_seed())

    def _preview_texture(self) -> arcade.Texture:
        world = build_world(seed=self.seed, config=self.config)
        return preview_texture(world, f"{self.seed}:{self.config.rock_fill}:{self.config.deposit_count}")

    def _refresh_preview(self) -> None:
        self.preview.texture = self._preview_texture()

    def _start(self) -> None:
        self._on_start(self.config, self.seed)
