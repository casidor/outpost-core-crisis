from collections.abc import Mapping

from src.balance import Endgame

RESOURCE_NAMES = {
    "iron": "Залізна руда",
    "copper": "Мідна руда",
    "crystal": "Кристали",
    "coal": "Вугілля",
    "steel": "Сталь",
    "wire": "Дріт",
    "electronics": "Електроніка",
    "quantum_core": "Квантове ядро",
}

BUILDING_NAMES = {
    "command_center": "Командний центр",
    "node": "Вузол",
    "coal_generator": "Вугільний генератор",
    "solar_panel": "Сонячна панель",
    "geothermal": "Геотермальний генератор",
    "drill_1": "Бур",
    "smelter": "Плавильня",
    "wire_mill": "Волочильня",
    "assembler": "Збирач електроніки",
    "quantum_lab": "Квантовий синтезатор",
    "pulse": "Імпульсна установка",
    "shield": "Купольний генератор",
    "repair_station": "Ремонтна станція",
    "megastructure": "Мегаструктура",
}

BUILDING_DESCRIPTIONS = {
    "command_center": "Серце аванпосту: сховище, вузол мережі й резервне живлення.",
    "node": "Передає енергію й ресурси: з'єднується з вузлами поруч і живить будівлі в радіусі.",
    "coal_generator": "Спалює вугілля зі складу: дешевий і потужний, але гарячий і кличе корозію.",
    "solar_panel": "Слабка, але холодна: корозія її не помічає.",
    "geothermal": "Енергія з електромагнітного поля планети: дорогий, потужний, без палива.",
    "drill_1": "Видобуває руду з родовища під собою й відправляє мережею на склад.",
    "smelter": "Сплавляє залізну руду з вугіллям у сталь.",
    "wire_mill": "Протягує мідь крізь вали у тонкий дріт.",
    "assembler": "Збирає плати з дроту й кристалів.",
    "quantum_lab": "Стискає електроніку й кристали в квантове ядро. Потребує багато енергії.",
    "pulse": "Накопичує енергію і випускає імпульс у вибрану зону: випалює корозію та ранить ядро.",
    "shield": "Тримає купол, крізь який корозія не проходить ні ззовні, ні зсередини.",
    "repair_station": "Поступово лагодить пошкоджені споруди поруч. Руїни не відновлює.",
    "megastructure": "Синхронізується з ядром планети: потребує величезного заряду енергії.",
}


STAGE_NAMES = {1: "Калібрування", 2: "Резонанс", 3: "Синхронізація"}

GOAL_TEXTS = {
    "drill_iron": "Постав бур на залізну руду",
    "drill_coal": "Постав бур на вугілля",
    "coal_generator": "Збудуй вугільний генератор",
    "smelter": "Збудуй плавильню",
    "drill_copper": "Постав бур на мідну руду",
    "wire_mill": "Збудуй волочильню",
    "drill_crystal": "Постав бур на кристали",
    "assembler": "Збудуй збирач електроніки",
    "pulse": "Збудуй імпульсну установку",
    "quantum_lab": "Збудуй квантовий синтезатор",
    "megastructure": "Збудуй Мегаструктуру",
    "restore_megastructure": "Віднови Мегаструктуру",
    "charge": "Заряджай Мегаструктуру: {stage}/{stages}",
}

MAP_TYPE_NAMES = {
    "canyons": "Каньйони",
    "mixed": "Змішана",
    "wasteland": "Пустир",
}

DIFFICULTY_NAMES = {
    "easy": "Легка",
    "normal": "Нормальна",
    "hard": "Важка",
    "custom": "Власна",
}


def resource_name(kind: str) -> str:
    return RESOURCE_NAMES.get(kind, kind)


def building_name(kind: str) -> str:
    return BUILDING_NAMES.get(kind, kind)


def map_type_name(kind: str) -> str:
    return MAP_TYPE_NAMES.get(kind, kind)


def difficulty_name(kind: str) -> str:
    return DIFFICULTY_NAMES.get(kind, kind)


def goal_text(kind: str, stage: int = 0) -> str:
    """Goal line text; charging goals show the stage, e.g. 2/3."""
    return GOAL_TEXTS.get(kind, kind).format(stage=stage, stages=Endgame.STAGES)


def building_description(kind: str) -> str:
    return BUILDING_DESCRIPTIONS.get(kind, "")


def format_cost(cost: Mapping[str, int]) -> str:
    return ", ".join(f"{amount} {resource_name(kind)}" for kind, amount in cost.items())
