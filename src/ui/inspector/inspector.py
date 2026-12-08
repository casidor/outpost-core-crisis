from functools import partial

from arcade.gui import UIAnchorLayout, UIBoxLayout, UISpace

from src.ui.graphics import ui_atlas
from src.ui.inspector.describers import TABS, Gauge
from src.ui.theme import BAR_HEIGHT, DIM_TEXT_COLOR, FONT_SIZE, px
from src.ui.widgets import Button, Label, Meter, Panel, Portrait, fixed_cell

WIDTH = 280
EDGE = 4
GAP = 4
TAB_SIZE = 30
PORTRAIT_SIZE = 72
GAUGE_LABEL_WIDTH = 80
GAUGE_WIDTH = 110
GAUGE_HEIGHT = 12
GAUGE_TEXT_WIDTH = 70
ACTION_WIDTH = 120
ACTION_HEIGHT = 30
TITLE_SIZE = FONT_SIZE + 3
REFRESH_INTERVAL = 0.25


class GaugeRow:
    def __init__(self, gauge: Gauge):
        self.label = Label(gauge.label, color=DIM_TEXT_COLOR)
        self.meter = Meter(GAUGE_WIDTH, GAUGE_HEIGHT, gauge.color, gauge.value)
        self.text = Label(gauge.text)
        self.row = UIBoxLayout(
            vertical=False,
            space_between=px(GAP),
            children=[
                fixed_cell(self.label, GAUGE_LABEL_WIDTH, "left"),
                self.meter,
                fixed_cell(self.text, GAUGE_TEXT_WIDTH, "right"),
            ],
        )

    def update(self, gauge: Gauge):
        self.meter.color = gauge.color
        self.meter.value = gauge.value
        self.text.set_text(gauge.text)


class Inspector:
    def __init__(self, world, network, commands, on_close):
        self.world = world
        self.network = network
        self._commands = commands
        self._revision = None
        self._refresh_left = 0.0
        self._shown_lines = None
        self._shown_actions = None
        self._gauge_rows: list[GaugeRow] = []
        self._action_buttons: list[Button] = []
        self.cell = None
        self.tab = 0

        self._tab_buttons = [
            Button("", partial(self.show_tab, index), TAB_SIZE, TAB_SIZE, tooltip=tab.name)
            for index, tab in enumerate(TABS)
        ]
        self._close_button = Button(
            "",
            on_close,
            TAB_SIZE,
            TAB_SIZE,
            tooltip="Закрити (Esc)",
            image=ui_atlas.icon("close", DIM_TEXT_COLOR),
        )
        tabs = UIBoxLayout(vertical=False, space_between=px(GAP), children=self._tab_buttons)
        header = UIAnchorLayout(size_hint=(1, None), height=px(TAB_SIZE))
        header.add(tabs, anchor_x="left")
        header.add(self._close_button, anchor_x="right")

        self.portrait = Portrait(PORTRAIT_SIZE)
        self.title = Label(" ", size=TITLE_SIZE)
        summary = UIBoxLayout(
            vertical=False,
            space_between=px(10),
            align="top",
            children=[self.portrait, self.title],
        )
        self.gauges = UIBoxLayout(vertical=True, space_between=px(4), align="left")
        self.lines = UIBoxLayout(vertical=True, space_between=px(2), align="left")
        self.actions = UIBoxLayout(vertical=False, space_between=px(GAP))

        self.panel = Panel(
            [UISpace(width=px(WIDTH), height=0), header, summary, self.gauges, self.lines, self.actions],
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
            align_x=-px(EDGE),
            align_y=px(BAR_HEIGHT) + px(GAP),
        )

        world.deposits.subscribe(self._on_cell_changed)
        world.buildings.subscribe(self._on_cell_changed)

    def dispose(self):
        self.world.deposits.unsubscribe(self._on_cell_changed)
        self.world.buildings.unsubscribe(self._on_cell_changed)

    def inspect(self, cell):
        if cell is None or cell == self.cell:
            return
        self.cell = cell
        self.tab = self._top_tab(cell)
        self.panel.visible = True
        self.refresh()

    def close(self):
        self.cell = None
        self.panel.visible = False

    @property
    def open(self):
        return self.panel.visible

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

    def _update_tabs(self):
        for index, (tab, button) in enumerate(zip(TABS, self._tab_buttons)):
            selected = index == self.tab
            button.selected = selected
            button.image = ui_atlas.icon(tab.icon, tab.color if selected else DIM_TEXT_COLOR)
            button.trigger_render()

    def refresh(self):
        self._update_tabs()
        if self.cell is None:
            return
        tab = TABS[self.tab]
        value = tab.value(self.world, self.network, self.cell)
        if value is None:
            self.title.set_text(tab.empty)
            self.portrait.show(None, None)
            self._show_gauges([])
            self._show_lines([])
            self._show_actions([])
            return
        description = tab.describer(value).describe(value, self.world, self.cell)
        self.title.set_text(description.title)
        self.portrait.show(description.image, description.color)
        self._show_gauges(description.gauges)
        self._show_lines(description.lines)
        self._show_actions(description.actions)

    def _show_gauges(self, gauges):
        labels = [gauge.label for gauge in gauges]
        if labels != [row.label.text for row in self._gauge_rows]:
            self.gauges.clear()
            self._gauge_rows = [GaugeRow(gauge) for gauge in gauges]
            for row in self._gauge_rows:
                self.gauges.add(row.row)
        for row, gauge in zip(self._gauge_rows, gauges):
            row.update(gauge)

    def _show_lines(self, lines):
        if lines == self._shown_lines:
            return
        self._shown_lines = lines
        self.lines.clear()
        for line in lines:
            self.lines.add(Label(line, width=WIDTH, multiline=True))

    def _show_actions(self, actions):
        actions = [(text, command, self.cell) for text, command in actions]
        if actions == self._shown_actions:
            return
        self._shown_actions = actions
        self.actions.clear()
        self._action_buttons = []
        for text, command, cell in actions:
            handler = partial(self._commands[command], *cell)
            button = Button(text, handler, ACTION_WIDTH, ACTION_HEIGHT)
            self._action_buttons.append(button)
            self.actions.add(button)

    def update(self, delta_time):
        if not self.panel.visible:
            return
        self._refresh_left -= delta_time
        if self._revision != self.network.revision or self._refresh_left <= 0:
            self._revision = self.network.revision
            self._refresh_left = REFRESH_INTERVAL
            self.refresh()

    def set_enabled(self, enabled):
        for button in (*self._tab_buttons, self._close_button, *self._action_buttons):
            button.disabled = not enabled
