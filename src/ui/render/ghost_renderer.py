"""Translucent preview of the building being placed, tinted by whether it fits."""

import arcade

from src.ui.graphics import sprites
from src.ui.render.building_renderer import DRILL, SPRITE_KINDS
from src.ui.render.layer_renderer import LayerRenderer
from src.world.layer import Cell
from src.world.world import World

GHOST_ALPHA = 170
FITS_TINT = (170, 255, 170)
BLOCKED_TINT = (255, 120, 120)


class GhostRenderer(LayerRenderer):
    """One body sprite, plus a head sprite for drills, moved to the hovered cell."""

    def __init__(self, world: World) -> None:
        super().__init__(world)
        self._body = arcade.Sprite()
        self._head = arcade.Sprite()
        self._sprites: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self._sprites.append(self._body)
        self._sprites.append(self._head)
        self._kind: str | None = None

    def draw(self, tool: str | None, cell: Cell | None, fits: bool) -> None:
        """Draw tool on cell; red when it cannot be built there."""
        if tool is None or cell is None:
            return
        if tool != self._kind:
            self._kind = tool
            self._show_kind(SPRITE_KINDS.get(tool, tool))
        tint = FITS_TINT if fits else BLOCKED_TINT
        center_x, center_y = self.cell_center(*cell)
        for sprite in (self._body, self._head):
            sprite.center_x = center_x
            sprite.center_y = center_y
            sprite.color = arcade.types.Color(*tint, GHOST_ALPHA)
        self._sprites.draw(pixelated=True)

    def _show_kind(self, kind: str) -> None:
        self._body.texture = sprites.building(kind, 0)
        self._head.visible = kind == DRILL
        if kind == DRILL:
            self._head.texture = sprites.drill_head(0)
