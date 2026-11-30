import arcade

from src.ui import sprites
from src.ui.layer_renderer import SpriteLayerRenderer
from src.ui.sprite_layout import BODY_FRAMES, DRILL_HEAD_FRAMES

UNPOWERED_BRIGHTNESS = 0.4
DISABLED_BRIGHTNESS = 0.2

BODY_FPS = 6.0
DRILL_HEAD_FPS = 12.0

SPRITE_KINDS = {
    "drill_1": "drill",
    "pulse": "node",
    "shield": "node",
    "repair_station": "node",
    "smelter": "node",
    "wire_mill": "node",
    "assembler": "node",
    "quantum_lab": "node",
}
SPRITE_TINTS = {
    "pulse": (255, 140, 210),
    "shield": (150, 230, 255),
    "repair_station": (150, 255, 170),
    "smelter": (255, 170, 90),
    "wire_mill": (240, 170, 120),
    "assembler": (255, 225, 120),
    "quantum_lab": (200, 150, 255),
}
WHITE = (255, 255, 255)
RUIN_TINT = (90, 75, 70)
DRILL = "drill"


def brightness(building):
    if building.ruined:
        return 1.0
    if not building.enabled:
        return DISABLED_BRIGHTNESS
    if building.network is None and not building.is_node:
        return UNPOWERED_BRIGHTNESS
    if building.spec.power_use > 0:
        return UNPOWERED_BRIGHTNESS + (1 - UNPOWERED_BRIGHTNESS) * building.power
    return 1.0


def activity(building):
    if not building.operational:
        return 0.0
    if building.idle_reason is not None:
        return 0.0
    if building.network is None and not building.is_node:
        return 0.0
    if building.spec.power_use > 0:
        return building.power
    return 1.0


def sprite_kind(building):
    return SPRITE_KINDS.get(building.kind, building.kind)


class BuildingRenderer(SpriteLayerRenderer):
    def __init__(self, world):
        self._heads = arcade.SpriteList()
        self._head_by_cell = {}
        self._clock = {}
        super().__init__(world, world.buildings)

    def create_sprite(self, x, y, building):
        center_x, center_y = self.cell_center(x, y)
        return arcade.Sprite(center_x=center_x, center_y=center_y)

    def on_cell_changed(self, x, y, building):
        super().on_cell_changed(x, y, building)
        if building is None:
            self._clock.pop((x, y), None)
            self._set_head(x, y, False)

    def _set_head(self, x, y, wanted):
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

    def update_sprite(self, sprite, building):
        x, y = self.cell_of(sprite)
        kind = sprite_kind(building)
        is_drill = kind == DRILL
        frame = int(self._clock.get((x, y), 0.0))
        if is_drill:
            sprite.texture = sprites.building(DRILL, 0)
        else:
            sprite.texture = sprites.building(kind, frame % BODY_FRAMES)
        factor = brightness(building)
        base = RUIN_TINT if building.ruined else SPRITE_TINTS.get(building.kind, WHITE)
        tint = tuple(int(channel * factor) for channel in base)
        sprite.color = tint
        head = self._set_head(x, y, is_drill)
        if head is not None:
            head.texture = sprites.drill_head(frame % DRILL_HEAD_FRAMES)
            head.color = tint

    def update(self, delta_time):
        for (x, y), sprite in self._by_cell.items():
            building = self._layer.get(x, y)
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

    def draw(self):
        super().draw()
        self._heads.draw(pixelated=True)
