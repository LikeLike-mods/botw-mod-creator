# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The project: the list of changes the user wants to make.

A project is saved as a JSON file in the ``projects`` folder and later
turned into a mod by ``core/generator.py``.
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from botwlibs.app_dir import app_dir

# Dossier où sont sauvegardés les projets (à côté de core/)
PROJECTS_DIR = app_dir() / "projects"


@dataclass
class Element:
    """One modified actor (a weapon, an enemy, an armor...) with its changes.

    Attributes:
        type: Type name, e.g. ``"weapon"``.
        actor: Actor name, e.g. ``"Weapon_Sword_001"``.
        changes: ``{field_id: new_value}``, e.g. ``{"attack": 50}``.
    """
    type: str                                     # "weapon" pour l'instant
    actor: str                                    # "Weapon_Sword_001"
    changes: dict = field(default_factory=dict)   # {"attack": 50}

    def to_dict(self):
        """Return the element as a plain dict, ready to be saved as JSON."""
        return {"type": self.type, "actor": self.actor, "changes": dict(self.changes)}

    @classmethod
    def from_dict(cls, data):
        """Build an element from a dict read from a project file."""
        changes = dict(data.get("changes", {}))
        # anciens noms des deux champs de drop
        for old, new in (("drop_item", "drop:Normal:01:item"),
                         ("drop_chance", "drop:Normal:01:chance")):
            if old in changes:
                changes[new] = changes.pop(old)
        return cls(data["type"], data["actor"], changes)


class Project:
    """A named list of modified actors, which can be saved, loaded and generated."""
    def __init__(self, name, game="botw-wiiu"):
        """Create an empty project.

        Args:
            name: Name of the project, which is also the name of the mod.
            game: Target game version (only ``"botw-wiiu"`` for now).
        """
        self.name = name
        self.game = game
        self.elements = []

    # --- éléments et changements ---
    def find(self, element_type, actor):
        """Return the element for this type and actor, or ``None`` if it has no change."""
        for element in self.elements:
            if element.type == element_type and element.actor == actor:
                return element
        return None

    def set_change(self, element_type, actor, field_id, value):
        """Record that a field must take a value (the element is created if needed).

        Args:
            element_type: Type name, e.g. ``"weapon"``.
            actor: Actor name.
            field_id: The ``id`` of the field.
            value: The new value.
        """
        element = self.find(element_type, actor)
        if element is None:
            element = Element(element_type, actor)
            self.elements.append(element)
        element.changes[field_id] = value

    def remove_change(self, element_type, actor, field_id):
        """Cancel a change. An element left without changes is removed from the project."""
        element = self.find(element_type, actor)
        if element is None:
            return
        element.changes.pop(field_id, None)
        if not element.changes:
            self.elements.remove(element)

    # --- save / load ---

    def default_path(self):
        """Return the default file for this project: ``projects/<name>.json``.

        Characters that are not allowed in file names are replaced.
        """
        safe_name = re.sub(r"[^\w\- ]", "_", self.name).strip() or "projet"
        return PROJECTS_DIR / f"{safe_name}.json"

    def to_dict(self):
        """Return the whole project as a plain dict, ready to be saved as JSON."""
        return {
            "name": self.name,
            "game": self.game,
            "elements": [e.to_dict() for e in self.elements],
        }

    def save(self, path=None):
        """Save the project as a JSON file.

        Args:
            path: Where to save it. Defaults to ``default_path()``.

        Returns:
            The path of the file that was written.
        """
        path = Path(path) if path else self.default_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, path):
        """Read a project from a JSON file.

        Args:
            path: The project file.

        Returns
            The loaded ``Project``.
        """
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        project = cls(data["name"], data.get("game", "botw-wiiu"))
        project.elements = [Element.from_dict(e) for e in data.get("elements", [])]
        return project