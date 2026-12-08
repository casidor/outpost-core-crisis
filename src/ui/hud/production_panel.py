from arcade.gui import UIAnchorLayout, UIBoxLayout, UIImage, UISpace

from src.game.state import MAX_TARGET
from src.ui.graphics import sprites
from src.ui.graphics.sprite_layout import ITEM_SIZE
from src.ui.names import resource_name
from src.ui.theme import DIM_TEXT_COLOR, FONT_SIZE, GOLD, GREEN, RED, px, tx
from src.ui.widgets import Label, Panel, Slider, fixed_cell
from src.world.resources import RESOURCES

WIDTH = 380
GAP = 6
NAME_WIDTH = 170
SLIDER_WIDTH = 150
VALUE_WIDTH = 40
ROW_HEIGHT = 38
TARGET_STEP = 5
SMALL_FONT = FONT_SIZE - 2


def working_text(count):
    return f"{count} {'працює' if count == 1 else 'працюють'}"


def status(stats, kind, target):
    working = stats.working.get(kind, 0)
    starved = stats.starved.get(kind, 0)
    satisfied = stats.satisfied.get(kind, 0)
    if target == 0:
        return "не виробляти", DIM_TEXT_COLOR
    if starved:
        parts = [working_text(working)] if working else []
        parts.append(f"{starved} бракує сировини")
        return ", ".join(parts), RED
    if working:
        return working_text(working), GREEN
    if satisfied:
        return "ціль виконано", DIM_TEXT_COLOR
    return "немає заводів", DIM_TEXT_COLOR


class TargetRow:
    def __init__(self, kind, target, on_change):
        self.kind = kind
        self.status = Label("", color=DIM_TEXT_COLOR, size=SMALL_FONT)
        self._status_text = None
        self.value = Label(str(target))
        self.slider = Slider(SLIDER_WIDTH, target, 0, MAX_TARGET, step=TARGET_STEP)
        self.slider.event("on_change")(self._changed)
        self._on_change = on_change

        name = UIBoxLayout(
            vertical=True,
            align="left",
            space_between=0,
            children=[Label(resource_name(kind)), self.status],
        )
        icon = UIImage(texture=sprites.item(self.kind), width=tx(ITEM_SIZE), height=tx(ITEM_SIZE))
        left = UIBoxLayout(vertical=False, space_between=px(8), align="center", children=[icon, name])
        self.row = UIBoxLayout(
            vertical=False,
            space_between=px(GAP),
            align="center",
            children=[
                fixed_cell(left, NAME_WIDTH, "left", ROW_HEIGHT),
                fixed_cell(self.slider, SLIDER_WIDTH, "center", ROW_HEIGHT),
                fixed_cell(self.value, VALUE_WIDTH, "right", ROW_HEIGHT),
            ],
        )

    def _changed(self, event):
        amount = int(self.slider.value)
        self.value.set_text(str(amount))
        self._on_change(self.kind, amount)

    def update(self, stats, target):
        if not self.slider.pressed and int(self.slider.value) != target:
            self.slider.value = target
            self.value.set_text(str(target))
        text, color = status(stats, self.kind, target)
        if (text, color) != self._status_text:
            self._status_text = (text, color)
            self.status.set_text(text)
            self.status.update_font(font_color=color)


class ProductionPanel:
    def __init__(self, state, on_set_target):
        self.state = state
        self._rows = [
            TargetRow(kind, state.targets.get(kind, 0), on_set_target)
            for kind, spec in RESOURCES.items()
            if not spec.raw
        ]
        header = UIAnchorLayout(width=px(WIDTH), height=px(22), size_hint=None)
        header.add(Label("Цілі виробництва", color=GOLD), anchor_x="left")
        self.panel = Panel(
            [UISpace(width=px(WIDTH), height=0), header, *(row.row for row in self._rows)],
            space=4,
            align="left",
            accent="gold",
        )
        self.panel.visible = False

    def update(self):
        if not self.panel.visible:
            return
        for row in self._rows:
            row.update(self.state.production, self.state.targets.get(row.kind, 0))

    def set_enabled(self, enabled):
        for row in self._rows:
            row.slider.disabled = not enabled
