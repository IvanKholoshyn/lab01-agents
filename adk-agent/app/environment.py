"""Середовище агента: перевірені відомості про діаграми UML 2.5.

Детермінований код без LLM. Джерело фактів: OMG Unified Modeling Language,
version 2.5.1 (formal/17-12-05), https://www.omg.org/spec/UML/2.5.1/PDF:
class - п. 11.4; object - п. 9.8; component - п. 11.6; deployment - розд. 19;
use-case - розд. 18; activity - розд. 15; state - розд. 14; sequence - розд. 17;
поділ на структурні та поведінкові діаграми - додаток A.
"""

DIAGRAMS: dict[str, str] = {
    "class": (
        "Діаграма класів (структурна): показує класи з атрибутами та операціями "
        "і зв'язки між ними, зокрема асоціації, узагальнення та залежності."
    ),
    "object": (
        "Діаграма об'єктів (структурна): показує екземпляри класифікаторів, "
        "значення їхніх властивостей і зв'язки між ними, тобто знімок системи "
        "в певний момент."
    ),
    "component": (
        "Діаграма компонентів (структурна): показує модульні замінні частини "
        "системи, їхні надані та потрібні інтерфейси і з'єднання між ними."
    ),
    "deployment": (
        "Діаграма розгортання (структурна): показує, як артефакти розміщуються "
        "на вузлах (пристроях і середовищах виконання), та шляхи комунікації "
        "між вузлами."
    ),
    "use-case": (
        "Діаграма варіантів використання (поведінкова): показує акторів, систему "
        "та варіанти використання, тобто поведінку, корисну для акторів; між "
        "варіантами можливі відношення include та extend."
    ),
    "activity": (
        "Діаграма діяльності (поведінкова): описує поведінку як потік дій із "
        "потоками керування та об'єктів; підтримує розгалуження за умовами і "
        "паралельні гілки (fork, join)."
    ),
    "state": (
        "Діаграма станів (поведінкова): показує стани об'єкта і переходи між "
        "ними, які запускаються подіями та можуть мати умови (guard) і ефекти."
    ),
    "sequence": (
        "Діаграма послідовності (поведінкова): показує взаємодію учасників "
        "(lifelines) через повідомлення, упорядковані в часі згори донизу."
    ),
}

ALIASES: dict[str, str] = {"usecase": "use-case", "state-machine": "state"}

NOT_FOUND = "NOT_FOUND"


def normalize_name(name: str) -> str:
    """Зводить 'Use Case', 'use_case', ' USE-CASE diagram ' до ключа 'use-case'."""
    key = name.strip().lower().replace(" ", "-").replace("_", "-")
    key = key.removesuffix("-diagram")
    return ALIASES.get(key, key)


def lookup_uml_diagram(name: str) -> str:
    """Return verified information about one UML 2.5 diagram type.

    Use it when the user asks about a specific UML diagram such as class,
    object, component, deployment, use-case, activity, state or sequence.

    Args:
        name: English identifier of the diagram, for example "class" or
            "use-case".

    Returns:
        "<id>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in DIAGRAMS:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    return f"{key}: {DIAGRAMS[key]}"
