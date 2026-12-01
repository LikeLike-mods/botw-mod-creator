import json
import re
from dataclasses import dataclass, field
from pathlib import Path

# Dossier où sont sauvegardés les projets (à côté de core/)
PROJECTS_DIR = Path(__file__).resolve().parent.parent / "projects"


@dataclass
class Element:
    """Une chose modifiée : une arme, plus tard un ennemi, etc."""
    type: str                                     # "weapon" pour l'instant
    actor: str                                    # "Weapon_Sword_001"
    changes: dict = field(default_factory=dict)   # {"attack": 50}

    def to_dict(self):
        return {"type": self.type, "actor": self.actor, "changes": dict(self.changes)}

    @classmethod
    def from_dict(cls, data):
        return cls(data["type"], data["actor"], dict(data.get("changes", {})))


class Project:
    def __init__(self, name, game="botw-wiiu"):
        self.name = name
        self.game = game
        self.elements = []

    # --- éléments et changements ---
    def find(self, element_type, actor):
        """Renvoie l'élément correspondant, ou None."""
        for element in self.elements:
            if element.type == element_type and element.actor == actor:
                return element
        return None

    def set_change(self, element_type, actor, field_id, value):
        """Note qu'un champ doit prendre une valeur (crée l'élément si besoin)."""
        element = self.find(element_type, actor)
        if element is None:
            element = Element(element_type, actor)
            self.elements.append(element)
        element.changes[field_id] = value

    def remove_change(self, element_type, actor, field_id):
        """Annule un changement. Si l'élément n'a plus de changements, il disparaît."""
        element = self.find(element_type, actor)
        if element is None:
            return
        element.changes.pop(field_id, None)
        if not element.changes:
            self.elements.remove(element)

    # --- save / load ---

    def default_path(self):
        safe_name = re.sub(r"[^\w\- ]", "_", self.name).strip() or "projet"
        return PROJECTS_DIR / f"{safe_name}.json"

    def to_dict(self):
        return {
            "name": self.name,
            "game": self.game,
            "elements": [e.to_dict() for e in self.elements],
        }

    def save(self, path=None):
        path = Path(path) if path else self.default_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        project = cls(data["name"], data.get("game", "botw-wiiu"))
        project.elements = [Element.from_dict(e) for e in data.get("elements", [])]
        return project