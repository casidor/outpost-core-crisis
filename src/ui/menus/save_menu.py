"""Save and load menus: slot list with tabs, actions per slot and confirmations."""

from collections.abc import Callable
from functools import partial

from arcade.gui import UIAnchorLayout, UIBoxLayout, UIWidget

from src.game.save.slots import SaveInfo, autosaves, delete_save, manual_slots
from src.ui.hud.hud import clock_text
from src.ui.menus.confirm_dialog import ConfirmDialog
from src.ui.theme import DIM_TEXT_COLOR, FONT_SIZE_BIG, px
from src.ui.widgets import Button, Label, Panel, Title, fixed_cell

LOAD = "load"
SAVE = "save"
MANUAL = "manual"
AUTO = "auto"
TAB_NAMES = {MANUAL: "Збереження", AUTO: "Автозбереження"}
TITLES = {LOAD: "Завантаження", SAVE: "Збереження"}
STATUS_NAMES = {"won": "перемога", "lost": "поразка"}

TAB_WIDTH = 200
TAB_HEIGHT = 40
INFO_WIDTH = 300
ACTION_WIDTH = 140
ACTION_HEIGHT = 36
BACK_WIDTH = 260
BACK_HEIGHT = 44

PathHandler = Callable[[str], None]


def describe(info: SaveInfo) -> str:
    """One-line slot summary: game time, save date and the result if finished."""
    if not info.exists:
        return "порожньо"
    if not info.readable or info.saved_at is None:
        return "пошкоджено"
    parts = [f"гра {clock_text(info.elapsed)}", info.saved_at.strftime("%d.%m %H:%M")]
    if info.status in STATUS_NAMES:
        parts.append(STATUS_NAMES[info.status])
    return " · ".join(parts)


class SaveMenu:
    """Slot list for saving (manual slots) or loading (manual and auto tabs).

    on_pick gets the chosen file path. Overwriting, deleting and, if asked,
    loading go through a confirmation dialog that hides the list meanwhile.
    """

    def __init__(
        self,
        mode: str,
        on_pick: PathHandler,
        on_back: Callable[[], None],
        confirm_load: bool = False,
    ) -> None:
        self.mode = mode
        self.on_pick = on_pick
        self.on_back = on_back
        self.confirm_load = confirm_load
        self.tab = MANUAL
        self._open = False

        tabs = [MANUAL, AUTO] if mode == LOAD else [MANUAL]
        self.tab_buttons = {
            tab: Button(TAB_NAMES[tab], partial(self.show_tab, tab), TAB_WIDTH, TAB_HEIGHT)
            for tab in tabs
        }
        self.rows = UIBoxLayout(vertical=True, space_between=px(8), align="left")
        children: list[UIWidget] = [Title(TITLES[mode], size=FONT_SIZE_BIG)]
        if len(tabs) > 1:
            children.append(
                UIBoxLayout(
                    vertical=False, space_between=px(8), children=list(self.tab_buttons.values())
                )
            )
        children += [self.rows, Button("Назад", on_back, BACK_WIDTH, BACK_HEIGHT)]
        self.panel = Panel(children, space=14, padding=30)
        self.panel.visible = False
        self.dialog = ConfirmDialog()

        self.root = UIAnchorLayout()
        self.root.add(self.panel, anchor_x="center", anchor_y="center")
        self.root.add(self.dialog.panel, anchor_x="center", anchor_y="center")

    @property
    def visible(self) -> bool:
        return self._open

    @visible.setter
    def visible(self, value: bool) -> None:
        self._open = value
        if value:
            self.show_tab(MANUAL)
        elif self.dialog.visible:
            self.dialog.close()
        self.panel.visible = value

    def escape(self) -> None:
        """Esc closes the dialog first, then the menu."""
        if self.dialog.visible:
            self.dialog.close()
        else:
            self.on_back()

    def show_tab(self, tab: str) -> None:
        self.tab = tab
        for name, button in self.tab_buttons.items():
            button.selected = name == tab
        self.refresh()

    def refresh(self) -> None:
        """Re-read slot files from disk and rebuild the rows of the current tab."""
        self.rows.clear()
        infos = manual_slots() if self.tab == MANUAL else autosaves()
        if not infos:
            self.rows.add(Label("Автозбережень ще немає", color=DIM_TEXT_COLOR))
        for index, info in enumerate(infos, start=1):
            name = f"Слот {index}" if self.tab == MANUAL else "Авто"
            self.rows.add(self._row(name, info))

    def _row(self, name: str, info: SaveInfo) -> UIBoxLayout:
        row = UIBoxLayout(vertical=False, space_between=px(8))
        row.add(fixed_cell(Label(f"{name} · {describe(info)}"), INFO_WIDTH, height=ACTION_HEIGHT))
        if self.mode == LOAD:
            load = self._action("Завантажити", partial(self._load, name, info))
            load.disabled = not info.readable
            row.add(load)
        else:
            row.add(self._action("Зберегти", partial(self._save, name, info)))
        if self.tab == MANUAL:
            delete = self._action("Видалити", partial(self._delete, name, info))
            delete.disabled = not info.exists
            row.add(delete)
        return row

    def _action(self, text: str, handler: Callable[[], None]) -> Button:
        return Button(text, handler, ACTION_WIDTH, ACTION_HEIGHT)

    def _load(self, name: str, info: SaveInfo) -> None:
        if self.confirm_load:
            message = f"Завантажити «{name}»? Незбережений прогрес буде втрачено."
            self._confirm(message, partial(self.on_pick, info.path))
        else:
            self.on_pick(info.path)

    def _save(self, name: str, info: SaveInfo) -> None:
        if info.exists:
            self._confirm(f"Перезаписати «{name}»?", partial(self.on_pick, info.path))
        else:
            self.on_pick(info.path)

    def _delete(self, name: str, info: SaveInfo) -> None:
        self._confirm(f"Видалити «{name}»?", partial(delete_save, info.path))

    def _confirm(self, message: str, action: Callable[[], None]) -> None:
        self.panel.visible = False
        self.dialog.show(message, action, on_close=self._after_dialog)

    def _after_dialog(self) -> None:
        """Show the list again (with fresh rows) if the menu is still open."""
        if self._open:
            self.panel.visible = True
            self.refresh()
