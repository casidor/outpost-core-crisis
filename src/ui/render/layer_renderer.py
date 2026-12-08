"""Base classes for world renderers: cell geometry and one sprite per layer cell."""

from typing import Generic, TypeVar

import arcade

from src.world.layer import Cell, Layer
from src.world.world import World

TILE_SIZE = 32

T = TypeVar("T")


class LayerRenderer:
    """Draws part of the world; converts between grid cells and world pixels."""

    def __init__(self, world: World) -> None:
        self.world = world

    def cell_rect(self, x: int, y: int) -> tuple[int, int, int, int]:
        """(left, bottom, width, height) of a cell in world pixels."""
        return x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE

    def cell_center(self, x: int, y: int) -> tuple[float, float]:
        return x * TILE_SIZE + TILE_SIZE / 2, y * TILE_SIZE + TILE_SIZE / 2

    def cell_of(self, sprite: arcade.Sprite) -> Cell:
        """Cell under the sprite's center."""
        return int(sprite.center_x // TILE_SIZE), int(sprite.center_y // TILE_SIZE)


class SpriteLayerRenderer(LayerRenderer, Generic[T]):
    """Keeps one sprite per occupied cell of a layer in sync with the layer.

    Subclasses say how a sprite is created and how it shows a value; this class
    listens to the layer and adds, updates or removes sprites as cells change.
    """

    def __init__(self, world: World, layer: Layer[T]) -> None:
        super().__init__(world)
        self._layer = layer
        self._sprites: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self._by_cell: dict[Cell, arcade.Sprite] = {}
        for x, y, value in layer.occupied():
            self.on_cell_changed(x, y, value)
        layer.subscribe(self.on_cell_changed)

    def on_cell_changed(self, x: int, y: int, value: T | None) -> None:
        sprite = self._by_cell.get((x, y))
        if value is None:
            if sprite is not None:
                sprite.remove_from_sprite_lists()
                del self._by_cell[(x, y)]
            return
        if sprite is None:
            sprite = self.create_sprite(x, y, value)
            self._sprites.append(sprite)
            self._by_cell[(x, y)] = sprite
        self.update_sprite(sprite, value)

    def refresh_all(self) -> None:
        """Re-apply update_sprite to every sprite, e.g. after outside state changed."""
        for (x, y), sprite in self._by_cell.items():
            value = self._layer.get(x, y)
            if value is not None:
                self.update_sprite(sprite, value)

    def create_sprite(self, x: int, y: int, value: T, /) -> arcade.Sprite:
        raise NotImplementedError

    def update_sprite(self, sprite: arcade.Sprite, value: T, /) -> None:
        pass

    def draw(self) -> None:
        self._sprites.draw(pixelated=True)
