from src.world.buildings import PulseEmitter


class WorldController:
    def __init__(self, game, camera, blocks):
        self.game = game
        self.camera = camera
        self._blocks = blocks
        self.tool = None
        self.aiming = None
        self.selected_cell = None
        self.hover = None
        self._mouse = None

    def update(self):
        if self.aiming is not None and not self._emitter_exists(self.aiming):
            self.aiming = None
        if self._mouse is None or self._blocks(*self._mouse):
            self.hover = None
        else:
            self.hover = self.cell_at(*self._mouse)

    @property
    def mouse(self):
        return self._mouse

    def mouse_move(self, x, y):
        self._mouse = (x, y)

    def click(self, x, y):
        cell = self.cell_at(x, y)
        if cell is None:
            return ""
        if self.aiming is not None:
            ok, reason = self.game.defense.fire_pulse(self.aiming, cell)
            if ok:
                self.aiming = None
            return reason
        if self.tool is None:
            self.selected_cell = cell
            return ""
        ok, reason = self.game.builder.build(self.tool, *cell)
        return "" if ok else reason

    def cell_at(self, screen_x, screen_y):
        x, y = self.camera.to_cell(screen_x, screen_y)
        if self.game.state.world.in_bounds(x, y):
            return x, y
        return None

    @property
    def busy(self):
        return self.tool is not None or self.aiming is not None

    def select_tool(self, kind):
        self.aiming = None
        self.tool = None if self.tool == kind else kind
        return self.tool

    def start_aim(self, cell):
        self.tool = None
        self.aiming = cell

    def deselect(self):
        self.selected_cell = None

    def clear_tool(self):
        self.tool = None
        self.aiming = None

    def _emitter_exists(self, cell):
        building = self.game.state.world.buildings.get(*cell)
        return isinstance(building, PulseEmitter)
