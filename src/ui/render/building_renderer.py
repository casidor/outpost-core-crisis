"""Buildings: animated while working, dimmed without power, ruins when destroyed."""

import arcade

from src.ui.graphics import sprites
from src.ui.graphics.sprite_layout import BODY_FRAMES, DRILL_HEAD_FRAMES
from src.ui.render.layer_renderer import SpriteLayerRenderer
from src.world.buildings import Building, Processor
from src.world.layer import Cell
from src.world.world import World

UNPOWERED_BRIGHTNESS = 0.4
DISABLED_BRIGHTNESS = 0.2

BODY_FPS = 6.0
DRILL_HEAD_FPS = 12.0

SPRITE_KINDS = {"drill_1": "drill"}
WHITE = (255, 255, 255)
DRILL = "drill"


def brightness(building: Building) -> float:
    """Tint level 0..1: disabled and unpowered buildings are drawn darker."""
    if building.ruined:
        return 1.0
    if not building.enabled:
        return DISABLED_BRIGHTNESS
    if building.network is None and not building.is_node:
        return UNPOWERED_BRIGHTNESS
    if building.spec.power_use > 0:
        return UNPOWERED_BRIGHTNESS + (1 - UNPOWERED_BRIGHTNESS) * building.power
    return 1.0


def activity(building: Building) -> float:
    """Animation speed 0..1: 0 when the building does nothing, power share otherwise."""
    if not building.operational:
        return 0.0
    if building.idle_reason is not None:
        return 0.0
    if isinstance(building, Processor) and not building.working:
        return 0.0
    if building.network is None and not building.is_node:
        return 0.0
    if building.spec.power_use > 0:
        return building.power
    return 1.0


def sprite_kind(building: Building) -> str:
    """Sprite name of a building kind; levels of one building share a sprite."""
    return SPRITE_KINDS.get(building.kind, building.kind)


class BuildingRenderer(SpriteLayerRenderer[Building]):
    """Building bodies plus a separate spinning head sprite on top of each drill."""

    def __init__(self, world: World) -> None:
        self._heads: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self._head_by_cell: dict[Cell, arcade.Sprite] = {}
        self._clock: dict[Cell, float] = {}
        super().__init__(world, world.buildings)

    def create_sprite(self, x: int, y: int, building: Building) -> arcade.Sprite:
        center_x, center_y = self.cell_center(x, y)
        return arcade.Sprite(center_x=center_x, center_y=center_y)

    def on_cell_changed(self, x: int, y: int, value: Building | None) -> None:
        super().on_cell_changed(x, y, value)
        if value is None:
            self._clock.pop((x, y), None)
            self._set_head(x, y, False)

    def _set_head(self, x: int, y: int, wanted: bool) -> arcade.Sprite | None:
        """Add or remove the drill head on a cell; returns the head if there is one."""
        head = self._head_by_cell.get((x, y))
        if wanted and head is None:
            center_x, center_y = self.cell_center(x, y)
            head = arcade.Sprite(
                sprites.drill_head(0), center_x=center_x, center_y=center_y
            )
            self._heads.append(head)
            self._head_by_cell[(x, y)] = head
        elif not wanted and head is not None:
            head.remove_from_sprite_lists()
            del self._head_by_cell[(x, y)]
        return head

    def update_sprite(self, sprite: arcade.Sprite, building: Building) -> None:
        x, y = self.cell_of(sprite)
        kind = sprite_kind(building)
        if building.ruined:
            sprite.texture = sprites.ruin(kind)
            sprite.color = WHITE
            self._set_head(x, y, False)
            return
        is_drill = kind == DRILL
        frame = int(self._clock.get((x, y), 0.0))
        if is_drill:
            sprite.texture = sprites.building(DRILL, 0)
        else:
            sprite.texture = sprites.building(kind, frame % BODY_FRAMES)
        level = int(255 * brightness(building))
        tint = (level, level, level)
        sprite.color = tint
        head = self._set_head(x, y, is_drill)
        if head is not None:
            head.texture = sprites.drill_head(frame % DRILL_HEAD_FRAMES)
            head.color = tint

    def update(self, delta_time: float) -> None:
        """Advance each building's animation clock by its activity."""
        for (x, y), sprite in self._by_cell.items():
            building = self._layer.get(x, y)
            if building is None:
                continue
            speed = activity(building)
            if speed <= 0:
                if self._clock.get((x, y)):
                    self._clock[(x, y)] = 0.0
                    self.update_sprite(sprite, building)
                continue
            fps = DRILL_HEAD_FPS if (x, y) in self._head_by_cell else BODY_FPS
            before = int(self._clock.get((x, y), 0.0))
            now = self._clock.get((x, y), 0.0) + delta_time * fps * speed
            self._clock[(x, y)] = now % (BODY_FRAMES * DRILL_HEAD_FRAMES)
            if int(now) != before:
                self.update_sprite(sprite, building)

    def draw(self) -> None:
        super().draw()
        self._heads.draw(pixelated=True)
