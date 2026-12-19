# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""In-game names of actors and items, read from ``data/botw_names.json``.

The game identifies things with internal names (``Item_Enemy_30``).
This module turns them into readable ones (``Ancient Core``) for the
interface, and back.
"""

import json
import re
from pathlib import Path

_FILE = Path(__file__).parent / "data" / "botw_names.json"
_NAMES = json.loads(_FILE.read_text(encoding="utf-8"))
_INTERNAL = re.compile(r"^[A-Za-z]+_\d+$")   # ex. « Armor_001 » : pas un vrai nom


def _is_drop_item(key, name):
    """Tell whether an entry of the names table is an item that an enemy can drop.

    Args:
        key: Internal name, e.g. ``"Item_Enemy_30"``.
        name: Readable name from the table.
    """
    if "[NUMBER]" in name or "/" in name:
        return False
    if key.startswith(("Item_CookSet", "Item_CookResult")):
        return False
    if key.startswith(("Item_", "PutRupee")):
        return True
    return key.startswith("Obj_") and "Arrow" in key   # paquets de flèches


_ITEMS = {k: v for k, v in _NAMES.items() if _is_drop_item(k, v)}

def item_choices():
    """Return the texts of the item drop-down, sorted alphabetically.

    Each text looks like ``"Ancient Core (Item_Enemy_30)"``. The internal name
    is kept because several items share the same readable name.
    """
    return sorted((f"{v} ({k})" for k, v in _ITEMS.items()), key=str.lower)


def item_to_text(key):
    """Turn an internal item name into its drop-down text.

    Unknown names are returned unchanged.
    """
    return f"{_ITEMS[key]} ({key})" if key in _ITEMS else key


def item_from_text(text):
    """Turn a drop-down text back into an internal item name.

    ``"Ancient Core (Item_Enemy_30)"`` gives ``"Item_Enemy_30"``. A text
    without brackets is returned as typed.
    """
    text = text.strip()
    if text.endswith(")") and "(" in text:
        text = text[text.rfind("(") + 1:-1]
    return text


def is_known_item(key):
    """Tell whether a name exists in the names table.

    Used to refuse item names that the game would not know.
    """
    return key in _NAMES


def actor_label(actor):
    """Return the name to show for an actor in the list.

    Looks like ``"Hylian Hood (Armor_001_Head)"``. If the table has no
    usable readable name (missing, ambiguous or purely technical), the
    internal name is returned alone.
    """
    name = _NAMES.get(actor)
    if (
        not name
        or name == actor
        or name == "???"
        or "/" in name              # plusieurs noms possibles (ex. toutes les variantes de Bokoblin)
        or "[NUMBER]" in name       # modèle de texte
        or _INTERNAL.match(name)    # nom technique, pas un nom de jeu
    ):
        return actor
    return f"{name} ({actor})"