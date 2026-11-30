from functools import partial

import arcade
from arcade.gui import UIAnchorLayout, UIBoxLayout, UISpace

from src.ui.inspector.describers import TABS
from src.ui.theme import BAR_HEIGHT, FONT_SIZE
from src.ui.widgets import Button, Label, Panel

WIDTH = 240
EDGE = 4
GAP = 4
TAB_SIZE = 32
SWATCH_SIZE = 24
ACTION_WIDTH = 110
ACTION_HEIGHT = 28
TITLE_SIZE = FONT_SIZE + 2
EMPTY_COLOR = arcade.color.TRANSPARENT_BLACK
REFRESH_INTERVAL = 0.25


class Inspector:
    def __init__(self, world, network, commands):
        self.world = world
        self.network = network
        self._commands = commands
        self._revision = None
        self._refresh_left = 0.0
        self._shown_lines = None
        self._shown_actions = None
        self.cell = None
        self.tab = 0

        self._tab_buttons = [
            Button(tab.icon, partial(self.show_tab, index), TAB_SIZE, TAB_SIZE, tooltip=tab.name)
            for index, tab in enumerate(TABS)
        ]
        tabs = UIBoxLayout(vertical=False, space_between=GAP, children=self._tab_buttons)

        self.swatch = UISpace(width=SWATCH_SIZE, height=SWATCH_SIZE)
        self.title = Label(" ", size=TITLE_SIZE)
        header = UIBoxLayout(
            vertical=False, space_between=8, children=[self.swatch, self.title]
        )
        self.lines = UIBoxLayout(vertical=True, space_between=2, align="left")
        self.actions = UIBoxLayout(vertical=False, space_between=GAP)

        self.panel = Panel(
            [UISpace(width=WIDTH, height=0), tabs, header, self.lines, self.actions],
            space=8,
            align="left",
            accent="orange",
        )
        self.panel.visible = False

        self.root = UIAnchorLayout()
        self.root.add(
            self.panel,
            anchor_x="right",
            anchor_y="bottom",
            align_x=-EDGE,
            align_y=BAR_HEIGHT + GAP,
        )

        world.deposits.subscribe(self._on_cell_changed)
        world.buildings.subscribe(self._on_cell_changed)

    def inspect(self, cell):
        if cell is None or cell == self.cell:
            return
        self.cell = cell
        self.tab = self._top_tab(cell)
        self.panel.visible = True
        self.refresh()

    def show_tab(self, index):
        self.tab = index
        self.refresh()

    def _top_tab(self, cell):
        for index in reversed(range(len(TABS))):
            tab = TABS[index]
            if tab.auto and tab.value(self.world, self.network, cell) is not None:
                return index
        return 0

    def _on_cell_changed(self, x, y, value):
        if (x, y) == self.cell:
            self.refresh()

    def refresh(self):
        for index, button in enumerate(self._tab_buttons):
            button.selected = index == self.tab
        if self.cell is None:
            return
        tab = TABS[self.tab]
        value = tab.value(self.world, self.network, self.cell)
        if value is None:
            self._show(tab.empty, EMPTY_COLOR, [], [])
            return
        description = tab.describer(value).describe(value, self.world, self.cell)
        self._show(
            description.title, description.color, description.lines, description.actions
        )

    def _show(self, title, color, lines, actions):
        self.title.set_text(title)
        self.swatch.with_background(color=color)
        if lines != self._shown_lines:
            self._shown_lines = lines
            self.lines.clear()
            for line in lines:
                self.lines.add(Label(line))
        actions = [(text, command, self.cell) for text, command in actions]
        if actions != self._shown_actions:
            self._shown_actions = actions
            self.actions.clear()
            for text, command, cell in actions:
                handler = partial(self._commands[command], *cell)
                self.actions.add(Button(text, handler, ACTION_WIDTH, ACTION_HEIGHT))

    def update(self, delta_time):
        self._refresh_left -= delta_time
        if self._revision != self.network.revision or self._refresh_left <= 0:
            self._revision = self.network.revision
            self._refresh_left = REFRESH_INTERVAL
            self.refresh()

    def set_enabled(self, enabled):
        for button in (*self._tab_buttons, *self.actions.children):
            button.disabled = not enabled
