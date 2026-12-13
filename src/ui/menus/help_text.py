"""Help pages in RichText markup: hand-written guides plus pages built from game data."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from src.input.hotkeys import HotkeyInfo, key_name
from src.ui.names import building_description, building_name, format_cost, resource_name
from src.world.buildings.catalog import BUILDING_TYPES
from src.world.buildings.specs import BuildingSpec, FuelGeneratorSpec, ProcessorSpec

HotkeySource = Callable[[], Sequence[HotkeyInfo]]


@dataclass(frozen=True)
class HelpSection:
    """One help page: a title for its button and a function that builds its markup."""

    title: str
    text: Callable[[], str]


GOAL = """\
## Перемога
Збудуй **Мегаструктуру** й заряди її енергією мережі — база синхронізується з ядром планети й очистить його від вірусу.
## Стадії зарядки
- **Калібрування**, **Резонанс**, **Синхронізація** — з кожною стадією вірус тисне сильніше.
- Ядра ростуть швидше, з'являються нові, а щупальця цілять у Мегаструктуру.
- Якщо її зруйнують, заряд скинеться до початку поточної стадії.
## Поразка
Корозія зруйнувала **командний центр**."""

FIRST_STEPS = """\
## Видобуток
- Постав **бури** на залізо й вугілля біля командного центру. Бур працює лише на родовищі.
## Енергія
- Збудуй **вугільний генератор**: командний центр дає зовсім мало енергії.
- Тягни **вузли** до дальніх родовищ. Будівлі під'єднуються до них самі.
## Розвиток
- **Плавильня** дає сталь — вона потрібна майже для всього далі.
- Знайди **мідь** і **кристали** для дроту й електроніки.
## Не зволікай
- Перше ядро корозії прийде, щойно база розігріється. Готуй захист заздалегідь."""

NETWORK = """\
## Вузли
- Вузли з'єднуються між собою в межах **дальності зв'язку**.
- Будівлі живляться в меншому **радіусі постачання**.
- Обидва радіуси видно на полі, коли вибираєш, що будувати.
## Ресурси
- Видобуте йде мережею на склад командного центру.
- Будівля без живлення стоїть.
## Брак енергії
- Усі споживачі сповільнюються однаково. Баланс видно на панелі енергії.
- Вимкнений вузол знеструмлює всю свою гілку — так можна заощадити енергію або «охолодити» ділянку.
## Розрив мережі
- Якщо корозія розірвала мережу, постав новий вузол, щоб з'єднати частини."""

PRODUCTION_GUIDE = """\
## Цілі виробництва
- На панелі «Виробництво» задай ціль для кожного ресурсу.
- Переробка працює, доки склад не набере ціль, і не спалює всю сировину.
## Родовища
- Родовища вичерпуються: тримай бури на кількох родовищах кожного типу."""

CORROSION = """\
## Тепло
- Кожна робоча будівля випромінює тепло. Генератори й переробка гарячі, сонячна панель — холодна.
- Карту тепла можна ввімкнути поверх поля.
## Загроза
- Чим гарячіша база, тим швидше росте загроза вірусу.
- Коли шкала заповнюється, вірус створює нове ядро або посилює наявне — і попереджає про це заздалегідь.
## Щупальця
- Повзуть до найгарячіших точок бази й обходять скелі.
- **Голова** б'є сильно, **слиз** лише повільно роз'їдає будівлі.
## Руїни
- Будівля без HP стає руїною.
- Руїну можна **відновити** за половину вартості, коли її клітинку очищено від корозії."""

DEFENSE = """\
## Імпульсна установка
- Накопичує заряд і б'є у вибрану зону: випалює корозію та ранить ядро.
- Постріл наводиться з інспектора установки.
- Обрізане щупальце в'яне, але згодом відростає. Знищене ядро зникає.
## Купольний генератор
- Корозія не проходить крізь купол ні ззовні, ні зсередини.
- Удари виснажують купол. Пробитий купол піднімається, лише коли повністю зарядиться.
## Ремонтна станція
- Поступово лагодить пошкоджені споруди поруч.
- Не лікує будівлі на заражених клітинах і не відновлює руїни.
## Знесення
- Ціла будівля повертає половину вартості, руїна — нічого."""

TIPS = """\
- **Відводь щупальця**: вимикай гарячі будівлі там, куди корозія не повинна дійти.
- **Сонячні панелі** майже не гріють — корозія їх не помічає.
- **Запас заліза** на вузол швидко лагодить розірвану мережу.
- **Скелі** — природний захист: вузькі проходи легше тримати.
- **Перед зарядкою** Мегаструктури збудуй оборону навколо неї — вона стане головною ціллю.
- **Пауза** працює й під час бою: плануй спокійно."""

BUILDING_GROUPS = (
    ("Основа", ("command_center", "node")),
    ("Енергія", ("coal_generator", "solar_panel", "geothermal")),
    ("Видобуток", ("drill_1",)),
    ("Переробка", ("smelter", "wire_mill", "assembler", "quantum_lab")),
    ("Оборона", ("pulse", "shield", "repair_station")),
    ("Мета", ("megastructure",)),
)
OTHER_GROUP = "Інше"

CAMERA_GROUP = "Камера"
MOUSE_LINES = (
    "`ЛКМ` Будувати вибране або вибрати клітину",
    "`ПКМ` Скасувати інструмент",
    "`ПКМ` / `СКМ` + тягнути: рухати камеру",
    "`WASD` / `Стрілки` Рухати камеру",
    "`Колесо` Масштаб",
)


def _amounts(amounts: dict[str, int], counts: bool = True) -> str:
    return " + ".join(
        f"{amount} {resource_name(kind)}" if counts else resource_name(kind)
        for kind, amount in amounts.items()
    )


def _building(spec: BuildingSpec) -> list[str]:
    stats = []
    if spec.cost:
        stats.append(format_cost(spec.cost))
    if spec.power_output:
        stats.append(f"енергія +{spec.power_output:g}")
    if spec.power_use:
        stats.append(f"енергія −{spec.power_use:g}")
    if isinstance(spec, FuelGeneratorSpec):
        stats.append(f"паливо: {resource_name(spec.fuel)}")
    lines = [f"### {building_name(spec.kind)}", building_description(spec.kind)]
    if stats:
        lines.append("= " + " · ".join(stats))
    if isinstance(spec, ProcessorSpec):
        lines.append(f"= {_amounts(spec.inputs)} → {_amounts(spec.outputs)}")
    return lines


def buildings_text() -> str:
    """Catalog buildings by group: name, description, cost, power and recipe."""
    groups = [(title, list(kinds)) for title, kinds in BUILDING_GROUPS]
    listed = {kind for _, kinds in groups for kind in kinds}
    other = [kind for kind in BUILDING_TYPES if kind not in listed]
    if other:
        groups.append((OTHER_GROUP, other))
    parts: list[str] = []
    for title, kinds in groups:
        parts.append(f"## {title}")
        for kind in kinds:
            spec = BUILDING_TYPES.get(kind)
            if spec is not None:
                parts.extend(_building(spec))
                parts.append("")
        if parts[-1] == "":
            parts.pop()
    return "\n".join(parts)


def production_text() -> str:
    """Processing chains from the catalog, then the hand-written guide."""
    chains = [
        f"- {_amounts(spec.inputs, counts=False)} → **{_amounts(spec.outputs, counts=False)}**"
        f" · {building_name(spec.kind)}"
        for spec in BUILDING_TYPES.values()
        if isinstance(spec, ProcessorSpec)
    ]
    return "## Ланцюжки\n" + "\n".join(chains) + "\n" + PRODUCTION_GUIDE


def controls_text(hotkeys: Sequence[HotkeyInfo]) -> str:
    """Hotkeys by group in binding order; keys with one label share a line."""
    groups: dict[str, dict[str, list[str]]] = {}
    for info in hotkeys:
        groups.setdefault(info.group, {}).setdefault(info.label, []).append(key_name(info.key))
    if CAMERA_GROUP not in groups:
        groups[CAMERA_GROUP] = {}
    parts: list[str] = []
    for group, labels in groups.items():
        parts.append(f"## {group}")
        for label, names in labels.items():
            parts.append(" / ".join(f"`{name}`" for name in names) + f" {label}")
        if group == CAMERA_GROUP:
            parts.extend(MOUSE_LINES)
    return "\n".join(parts)


def help_sections(hotkeys: HotkeySource) -> list[HelpSection]:
    """All help pages in display order."""
    return [
        HelpSection("Мета гри", lambda: GOAL),
        HelpSection("Перші кроки", lambda: FIRST_STEPS),
        HelpSection("Мережа й енергія", lambda: NETWORK),
        HelpSection("Виробництво", production_text),
        HelpSection("Тепло й корозія", lambda: CORROSION),
        HelpSection("Захист", lambda: DEFENSE),
        HelpSection("Будівлі", buildings_text),
        HelpSection("Керування", lambda: controls_text(hotkeys())),
        HelpSection("Поради", lambda: TIPS),
    ]
