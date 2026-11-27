import arcade

TILE_SIZE = 32


class LayerRenderer:
    def __init__(self, world):
        self.world = world

    def cell_rect(self, x, y):
        return x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE

    def cell_center(self, x, y):
        return x * TILE_SIZE + TILE_SIZE / 2, y * TILE_SIZE + TILE_SIZE / 2

    def cell_of(self, sprite):
        return int(sprite.center_x // TILE_SIZE), int(sprite.center_y // TILE_SIZE)


class SpriteLayerRenderer(LayerRenderer):
    def __init__(self, world, layer):
        super().__init__(world)
        self._layer = layer
        self._sprites = arcade.SpriteList()
        self._by_cell = {}
        for x, y, value in layer.occupied():
            self.on_cell_changed(x, y, value)
        layer.subscribe(self.on_cell_changed)

    def on_cell_changed(self, x, y, value):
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

    def refresh_all(self):
        for (x, y), sprite in self._by_cell.items():
            self.update_sprite(sprite, self._layer.get(x, y))

    def create_sprite(self, x, y, value, /):
        raise NotImplementedError

    def update_sprite(self, sprite, value, /):
        pass

    def draw(self):
        self._sprites.draw(pixelated=True)
