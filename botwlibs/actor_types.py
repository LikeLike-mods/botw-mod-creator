import json
from pathlib import Path

_DIR = Path(__file__).parent / "data" / "types"

def load_type(type_name):
    """
    Read the def from a type (ex:  weapon and so on)
    """

    path = _DIR / f"{type_name}.json"

    if not path.exists():
        raise ValueError(f"Type inconnu : {type_name}")

    return json.loads(path.read_text(encoding="utf-8"))


def all_types():
    """
    Return the list of all the def online
    """
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(_DIR.glob("*.json"))]
