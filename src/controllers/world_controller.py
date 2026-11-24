class WorldController:
    def __init__(self, game, camera, blocks):
        self.game = game
        self.camera = camera
        self._blocks = blocks
        self.tool = None
        self.selected_cell = None
        self.hover = None
        self._mouse = None

    def update(self):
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
        if self.tool is None:
            self.selected_cell = cell
            return ""
        ok, reason = self.game.build(self.tool, *cell)
        return "" if ok else reason

    def cell_at(self, screen_x, screen_y):
        x, y = self.camera.to_cell(screen_x, screen_y)
        if self.game.state.world.in_bounds(x, y):
            return x, y
        return None

    def select_tool(self, kind):
        self.tool = None if self.tool == kind else kind
        return self.tool

    def clear_tool(self):
        self.tool = None
