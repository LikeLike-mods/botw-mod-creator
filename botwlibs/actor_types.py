# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""
Loading the type definitions found in ``botwlibs/data/types/*.json``.

A *type* (weapon, enemy, armor, food...) is one JSON file that says which
actors it covers (``prefix``), where their parameters are, and which
fields can be edited. The format of a field is described in ``actor.py``.
Adding a new type only means adding a new JSON file.
"""


import json
from pathlib import Path

_DIR = Path(__file__).parent / "data" / "types"

def load_type(type_name):
    """
    Read the definition of one type.

    Args:
        >>> type_name: Name of the type, e.g. ``"weapon"`` (the JSON file name without its extension).

    Returns:
        >>> The definition as a dict.

    Raises:
        >>> ValueError: If no definition exists for this type.
    """

    path = _DIR / f"{type_name}.json"

    if not path.exists():
        raise ValueError(f"Type inconnu : {type_name}")

    return json.loads(path.read_text(encoding="utf-8"))


def all_types():
    """
    Read every available type definition, sorted by file name.

    Returns:
        A list of definitions (dicts). The interface uses it to fill thetype menu.

    """
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(_DIR.glob("*.json"))]

def type_of(actor_name):
    """Guess the type of an actor (``"weapon"``, ``"enemy"``...) from its name.

    Uses the ``prefix`` of every type definition.

    Returns:
        The type name, or ``None`` if no type covers this actor.
    """
    for definition in all_types():
        prefixes = definition["prefix"]
        if isinstance(prefixes, str):
            prefixes = [prefixes]
        if actor_name.startswith(tuple(prefixes)):
            return definition["type"]
    return None
