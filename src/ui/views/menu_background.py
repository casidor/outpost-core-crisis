"""Animated pixel-art backdrop of the main menu: base, lights, lasers and corrosion."""

import json
import math
import random
from collections.abc import Callable
from pathlib import Path

import arcade
from arcade.types import LBWH, Color
from PIL import Image

ASSETS = Path(__file__).resolve().parents[3] / "assets" / "ui"
IMAGE_PATH = ASSETS / "menu_background.png"
DATA_PATH = ASSETS / "menu_background.json"

BACKDROP = (5, 5, 12)
LOOP_TIME = 4.0
BOLT_INTERVAL = 0.25
BOLT_ANGLES = (-2.5, -1.6, -0.5, -2.0, -1.1)
BOLT_CHANCE = 0.6
CORE_RADIUS = 14
SPORE_COUNT = 70
STEAM_COUNT = 14
GLOW_TEXTURE_SIZE = 64
FADE_STEPS = 64
FADE_PIXELS = 40

STAR_TINT = 30
LASER_PULSE = (240, 255, 255)
LASER_GLOW = (120, 210, 255)
TENTACLE_PULSE = (255, 230, 255)
TENTACLE_GLOW = (200, 120, 255)
BOLT_COLOR = (235, 200, 255)
BOLT_GLOW = (180, 100, 255)
NETWORK_GLOW = (90, 190, 245)
CORE_GLOW = (170, 90, 230)
SPORE_COLORS = ((240, 200, 255), (190, 130, 250))
STEAM_NEAR = (130, 120, 130)
STEAM_FAR = (60, 50, 70)
DRILL_LIGHT = (150, 150, 160)
DRILL_DARK = (110, 110, 122)

Point = tuple[float, float]
RGB = tuple[int, int, int]


def wave(phase: float) -> float:
    return 0.5 + 0.5 * math.sin(phase * 2 * math.pi)


def mix(a: RGB, b: RGB, t: float) -> RGB:
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def make_glow_texture(size: int) -> arcade.Texture:
    image = Image.new("RGBA", (size, size))
    center = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            distance = math.hypot(x - center, y - center) / (size / 2)
            alpha = int(255 * math.exp(-4 * distance * distance)) if distance < 1 else 0
            image.putpixel((x, y), (255, 255, 255, alpha))
    return arcade.Texture(image, hash=f"menu:glow:{size}")


def make_fade_texture(vertical: bool) -> arcade.Texture:
    size = (1, FADE_STEPS) if vertical else (FADE_STEPS, 1)
    image = Image.new("RGBA", size)
    for step in range(FADE_STEPS):
        alpha = int(255 * (1 - step / FADE_STEPS))
        image.putpixel((0, step) if vertical else (step, 0), (*BACKDROP, alpha))
    return arcade.Texture(image, hash=f"menu:fade:{vertical}")


def point_on(points: list[Point], t: float) -> Point:
    t = max(0.0, min(0.999, t)) * (len(points) - 1)
    index = int(t)
    frac = t - index
    (x0, y0), (x1, y1) = points[index], points[index + 1]
    return x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac


class SpritePool:
    def __init__(self, factory: Callable[[], arcade.Sprite]) -> None:
        self.sprites: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self._factory = factory
        self._used = 0

    def begin(self) -> None:
        self._used = 0

    def add(self, x: float, y: float, width: float, height: float, color: RGB, alpha: int) -> None:
        if self._used == len(self.sprites):
            self.sprites.append(self._factory())
        sprite = self.sprites[self._used]
        self._used += 1
        sprite.position = (x, y)
        sprite.width = width
        sprite.height = height
        sprite.color = Color(*color, max(0, min(255, alpha)))
        sprite.visible = True

    def end(self) -> None:
        for index in range(self._used, len(self.sprites)):
            self.sprites[index].visible = False


class MenuBackground:
    def __init__(self) -> None:
        self.texture = arcade.load_texture(IMAGE_PATH)
        data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        self.cols, self.rows = data["size"]
        self.stars: list[tuple[int, int, int, float]] = [
            (x, y, brightness, phase) for x, y, brightness, phase in data["stars"]
        ]
        self.lasers: list[tuple[Point, Point]] = [
            ((ax, ay), (bx, by)) for ax, ay, bx, by in data["lasers"]
        ]
        self.tentacles: list[list[Point]] = [
            [(x, y) for x, y in points] for points in data["tentacles"]
        ]
        self.drills: list[tuple[int, int]] = [(x, y) for x, y in data["drills"]]
        self.generator: Point = (data["generator"][0], data["generator"][1])
        self.core: Point = (data["core"][0], data["core"][1])
        self.lights: list[Point] = [(x, y) for x, y in data["lights"]]

        self._rng = random.Random()
        core_x, core_y = self.core
        self.spores = [
            (
                self._rng.gauss(core_x - 40, 45),
                self._rng.gauss(core_y - 20, 30),
                self._rng.uniform(0.15, 0.5),
                self._rng.random(),
            )
            for _ in range(SPORE_COUNT)
        ]

        glow_texture = make_glow_texture(GLOW_TEXTURE_SIZE)
        self.fade_left = make_fade_texture(vertical=False)
        self.fade_top = make_fade_texture(vertical=True)
        self.pixels = SpritePool(lambda: arcade.SpriteSolidColor(1, 1, color=arcade.color.WHITE))
        self.glows = SpritePool(lambda: arcade.Sprite(glow_texture))

        self.time = 0.0
        self._bolts: list[tuple[int, int]] = []
        self._bolt_left = 0.0
        self.scale = 1
        self.offset = (0.0, 0.0)

    def resize(self, width: float, height: float) -> None:
        self.scale = max(1, round(max(width / self.cols, height / self.rows)))
        extra_height = height - self.rows * self.scale
        self.offset = (
            width - self.cols * self.scale,
            extra_height / 2 if extra_height < 0 else 0,
        )

    def update(self, delta_time: float) -> None:
        self.time += delta_time
        self._bolt_left -= delta_time
        if self._bolt_left <= 0:
            self._bolts = self._make_bolts()
            self._bolt_left = BOLT_INTERVAL

    def draw(self) -> None:
        left, bottom = self.offset
        rect = LBWH(left, bottom, self.cols * self.scale, self.rows * self.scale)
        arcade.draw_texture_rect(self.texture, rect, pixelated=True)
        fade_size = FADE_PIXELS * self.scale
        if left > 0:
            fade = LBWH(left, bottom, fade_size, self.rows * self.scale)
            arcade.draw_texture_rect(self.fade_left, fade)
        top = bottom + self.rows * self.scale
        if top < arcade.get_window().height:
            fade = LBWH(left, top - fade_size, self.cols * self.scale, fade_size)
            arcade.draw_texture_rect(self.fade_top, fade)

        self.pixels.begin()
        self.glows.begin()
        t = self.time / LOOP_TIME
        self._draw_lights(t)
        self._draw_stars()
        self._draw_lasers(t)
        self._draw_tentacles(t)
        self._draw_drills()
        self._draw_steam(t)
        self._draw_spores(t)
        self._draw_bolts()
        self.pixels.end()
        self.glows.end()

        self.pixels.sprites.draw(pixelated=True)
        ctx = arcade.get_window().ctx
        self.glows.sprites.draw(blend_function=(ctx.SRC_ALPHA, ctx.ONE))

    def _screen(self, x: float, y: float) -> Point:
        left, bottom = self.offset
        return left + (x + 0.5) * self.scale, bottom + (self.rows - y - 0.5) * self.scale

    def _vignette(self, x: float, y: float) -> float:
        dx = (x - self.cols / 2) / (self.cols / 2)
        dy = (y - self.rows / 2) / (self.rows / 2)
        return 1 - 0.55 * (dx * dx * 0.6 + dy * dy * 0.4)

    def _pixel(self, x: float, y: float, color: RGB, alpha: int = 255, width: int = 1) -> None:
        shade = self._vignette(x, y)
        color = (int(color[0] * shade), int(color[1] * shade), int(color[2] * shade))
        screen_x, screen_y = self._screen(int(x) + (width - 1) / 2, int(y))
        self.pixels.add(screen_x, screen_y, self.scale * width, self.scale, color, alpha)

    def _glow(self, x: float, y: float, radius: float, color: RGB, alpha: float) -> None:
        screen_x, screen_y = self._screen(x, y)
        size = radius * 2 * self.scale
        self.glows.add(screen_x, screen_y, size, size, color, int(alpha * 255))

    def _draw_lights(self, t: float) -> None:
        network = 0.25 + 0.35 * wave(t * 2)
        for x, y in self.lights:
            self._glow(x, y, 8, NETWORK_GLOW, network)
        core = 0.2 + 0.45 * wave(t * 3)
        self._glow(*self.core, 40, CORE_GLOW, core)
        self._glow(*self.core, 12, (220, 140, 255), core)

    def _draw_stars(self) -> None:
        for x, y, brightness, phase in self.stars:
            level = 0.45 + 0.55 * wave(self.time / LOOP_TIME * (1 + int(phase * 3)) + phase)
            color = (brightness, brightness, min(255, brightness + STAR_TINT))
            self._pixel(x, y, color, int(255 * level))

    def _draw_lasers(self, t: float) -> None:
        for index, ((ax, ay), (bx, by)) in enumerate(self.lasers):
            for shift in (0.0, 0.5):
                u = (t * 2 + index * 0.17 + shift) % 1.0
                x, y = ax + (bx - ax) * u, ay + (by - ay) * u
                self._pixel(x, y, LASER_PULSE)
                self._glow(x, y, 3, LASER_GLOW, 0.6)

    def _draw_tentacles(self, t: float) -> None:
        for index, points in enumerate(self.tentacles):
            for shift in (0.0, 0.33, 0.66):
                u = (t * 3 + index * 0.21 + shift) % 1.0
                x, y = point_on(points, u)
                fade = 1 - u * 0.6
                self._pixel(x, y, TENTACLE_PULSE, int(255 * fade))
                self._glow(x, y, 3, TENTACLE_GLOW, 0.5 * fade)

    def _draw_drills(self) -> None:
        turn = int(self.time * 12) % 2
        for x, base_y in self.drills:
            for row in range(4):
                color = DRILL_LIGHT if (row + turn) % 2 else DRILL_DARK
                width = 5 - 2 * (row // 2)
                self._pixel(x - 2 + row // 2, base_y + 1 + row, color, width=width)

    def _draw_steam(self, t: float) -> None:
        gx, gy = self.generator
        for index in range(STEAM_COUNT):
            rise = (index + t * STEAM_COUNT * 2) % STEAM_COUNT
            x = gx + int(math.sin(rise * 0.9 + t * 2 * math.pi) * 2 + rise * 0.5)
            y = gy - 18 - rise * 3
            self._pixel(x, y, mix(STEAM_NEAR, STEAM_FAR, rise / STEAM_COUNT))

    def _draw_spores(self, t: float) -> None:
        for x, y, speed, phase in self.spores:
            u = (phase + t * speed * 4) % 1.0
            px = x - u * 30
            py = y - u * 40 + math.sin((u + phase) * 2 * math.pi) * 3
            if 0 <= px < self.cols and 0 <= py < self.rows:
                color = SPORE_COLORS[0] if phase > 0.7 else SPORE_COLORS[1]
                self._pixel(px, py, color, int(255 * math.sin(u * math.pi)))

    def _draw_bolts(self) -> None:
        for x, y in self._bolts:
            self._pixel(x, y, BOLT_COLOR)
            self._glow(x, y, 2, BOLT_GLOW, 0.35)

    def _make_bolts(self) -> list[tuple[int, int]]:
        cells: list[tuple[int, int]] = []
        core_x, core_y = self.core
        for angle in BOLT_ANGLES:
            if self._rng.random() < BOLT_CHANCE:
                start = (core_x + math.cos(angle) * CORE_RADIUS, core_y + math.sin(angle) * CORE_RADIUS)
                self._walk(cells, start, 6 + self._rng.randrange(8), angle, branch=True)
        return list(dict.fromkeys(cells))

    def _walk(
        self, cells: list[tuple[int, int]], start: Point, length: int, angle: float, branch: bool
    ) -> None:
        x, y = start
        for _ in range(length):
            angle += self._rng.uniform(-0.4, 0.4)
            x += math.cos(angle) * 1.5
            y += math.sin(angle) * 1.5
            if not (0 <= x < self.cols and 0 <= y < self.rows):
                return
            cells.append((int(x), int(y)))
            if branch and self._rng.random() < 0.08:
                turn = self._rng.choice((-0.9, 0.9))
                self._walk(cells, (x, y), length // 3, angle + turn, branch=False)
