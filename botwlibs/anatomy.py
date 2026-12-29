# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The anatomy of an actor: which files it uses and where each value lives."""

from typing import NamedTuple

from .actorinfo import info_entry, info_key
from .names import item_to_text

# clé de l'ActorLink -> (dossier dans le pack, rôle)
_ROLES = {
    "GParamUser": ("GeneralParamList", "Main stats"),
    "ModelUser": ("ModelList", "3D model"),
    "DamageParamUser": ("DamageParam", "Damage taken"),
    "DropTableUser": ("DropTable", "Drops"),
    "PhysicsUser": ("Physics", "Physics"),
    "ASUser": ("ASList", "Animation states"),
    "AIProgramUser": ("AIProgram", "Behavior (AI)"),
    "AwarenessUser": ("Awareness", "Senses"),
}


class Node(NamedTuple):
    """One line of the tree."""
    text: str
    detail: str = ""
    children: tuple = ()


def _field_nodes(actor, path):
    """Return one node per editable field stored in the file ``path``."""
    nodes = []
    entry = info_entry(actor.name)
    for field_id, field in actor._fields.items():
        key = actor._file_key(field)
        try:
            if actor._path(key) != path:
                continue
            value = actor.get(field_id)
        except KeyError:
            continue   # ce champ n'existe pas pour cet acteur
        where = f"{field['section']} / {field['param']}"
        if key == "main" and field.get("info", True) and info_key(field) in entry:
            where += f"  (also in ActorInfo: {info_key(field)})"
        nodes.append(Node(f"{field['label']} = {value}", where))
    return tuple(nodes)


def _plain(value):
    """Plain number from an oead number."""
    return getattr(value, "v", value)


def _drop_nodes(actor, path):
    """Return one node per drop table of the file ``path``, with all its items."""
    objects = actor.pack.get_params(path).objects
    header = objects["Header"].params
    tables = []
    for t in range(1, int(_plain(header["TableNum"])) + 1):
        name = str(header[f"Table{t:02d}"])
        params = objects[name].params
        items = []
        for i in range(1, int(_plain(params["ColumnNum"])) + 1):
            item = str(params[f"ItemName{i:02d}"])
            chance = float(_plain(params[f"ItemProbability{i:02d}"]))
            editable = name == "Normal" and i == 1   # les seuls champs de enemy.json
            items.append(Node(f"{item_to_text(item)}: {chance:g} %",
                              "editable in the tool" if editable else "not editable yet"))
        low = int(_plain(params["RepeatNumMin"]))
        high = int(_plain(params["RepeatNumMax"]))
        tables.append(Node(f"Table {name}", f"draws: {low} to {high}", tuple(items)))
    return tuple(tables)


def anatomy(actor):
    """Describe an actor as a tree: pack, ActorLink, files, editable values.

    Args:
        actor: An opened ``Actor``.

    Returns:
        The root ``Node``.
    """
    files = [f.name for f in actor.pack.archive.get_files()]
    linked = []
    for link_key, (folder, role) in _ROLES.items():
        try:
            user = str(actor._link.params[link_key])
        except KeyError:
            continue
        if user == "Dummy":   # « Dummy » : l'acteur n'a pas ce fichier
            continue
        start = f"Actor/{folder}/{user}."
        path = next((name for name in files if name.startswith(start)), None)
        if path is None:
            linked.append(Node(f"{role}: {user}", f"{link_key}, not found in this pack"))
        else:
            read = _drop_nodes if link_key == "DropTableUser" else _field_nodes
            try:
                children = read(actor, path)
            except KeyError as e:   # format inattendu : on le montre dans l'arbre
                children = (Node("Could not read this file", f"missing name: {e}"),)
            linked.append(Node(f"{role}: {path}", link_key, children))

    link = Node(f"ActorLink: Actor/ActorLink/{actor.name}.bxml",
                "the table of contents", tuple(linked))
    return Node(f"{actor.name}.sbactorpack", f"{len(files)} files in the pack", (link,))