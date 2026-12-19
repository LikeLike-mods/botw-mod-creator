import json
import re
from pathlib import Path

_FILE = Path(__file__).parent / "data" / "botw_names.json"
_NAMES = json.loads(_FILE.read_text(encoding="utf-8"))
_INTERNAL = re.compile(r"^[A-Za-z]+_\d+$")   # ex. « Armor_001 » : pas un vrai nom


def _is_drop_item(key, name):
    """Garde les objets qu'un ennemi peut lâcher."""
    if "[NUMBER]" in name or "/" in name:
        return False
    if key.startswith(("Item_CookSet", "Item_CookResult")):
        return False
    if key.startswith(("Item_", "PutRupee")):
        return True
    return key.startswith("Obj_") and "Arrow" in key   # paquets de flèches


_ITEMS = {k: v for k, v in _NAMES.items() if _is_drop_item(k, v)}


def item_choices():
    """Textes affichés dans la liste : « Ancient Core (Item_Enemy_30) »."""
    return sorted((f"{v} ({k})" for k, v in _ITEMS.items()), key=str.lower)


def item_to_text(key):
    return f"{_ITEMS[key]} ({key})" if key in _ITEMS else key


def item_from_text(text):
    """« Ancient Core (Item_Enemy_30) » -> « Item_Enemy_30 »."""
    text = text.strip()
    if text.endswith(")") and "(" in text:
        text = text[text.rfind("(") + 1:-1]
    return text


def is_known_item(key):
    return key in _NAMES


_INTERNAL = re.compile(r"^[A-Za-z]+_\d+$")   # ex. « Armor_001 » : pas un vrai nom


def actor_label(actor):
    """
    Nom affiché d'un acteur : « Hylian Hood (Armor_001_Head) ».

    Si la table n'a pas de nom utilisable, on garde le nom interne.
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