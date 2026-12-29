# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Updating ``ActorInfo.product.sbyml``.

ActorInfo is a catalogue of every actor of the game. The menus (inventory,
item descriptions) read their numbers from it instead of loading the actor
packs. So when a value that is shown in a menu is changed in a pack, the
same value must also be written here, or the menu keeps showing the old one.
"""

import oead
from pathlib import Path

from .paths import find_file

_entries = None


def info_key(field):
    """Return the ActorInfo key that matches a field.

    By default it is the section name (first letter in lower case) followed
    by the parameter name: ``Item`` + ``SellingPrice`` gives
    ``itemSellingPrice``. A field can override it with ``info_key``.

    Args:
        field: A field definition from a type's JSON file.
    """
    if "info_key" in field:
        return field["info_key"]
    section = field["section"]
    return section[0].lower() + section[1:] + field["param"]

def info_entry(actor_name):
    """Return the ActorInfo entry of an actor (empty if there is none)."""
    global _entries
    if _entries is None:   # lu une seule fois, le fichier est gros
        source = find_file("Actor/ActorInfo.product.sbyml")
        if source is None:
            return {}
        info = oead.byml.from_binary(oead.yaz0.decompress(source.read_bytes()))
        _entries = {e["name"]: e for e in info["Actors"]}
    return _entries.get(actor_name, {})


def write_actorinfo(mod_dir, changes):
    """Write a modified ``ActorInfo.product.sbyml`` into the mod.

    The original file is read from the game, the given values are changed,
    and the result is written to ``<mod_dir>/content/Actor``. Keys that do not
    exist in an actor's entry are ignored. The file is written in big endian,
    the format of the Wii U version (Cemu).

    Note: the mod gets a full copy of this file, so another mod that also
    changes it will conflict with this one.

    Args:
        mod_dir: Folder of the mod being generated.
        changes: ``{actor_name: {actor_info_key: value}}``.

    Returns:
        The path of the file that was written.

    Raises:
        FileNotFoundError: If the game's ActorInfo cannot be found.
    """
    source = find_file("Actor/ActorInfo.product.sbyml")
    if source is None:
        raise FileNotFoundError("ActorInfo.product.sbyml introuvable")

    info = oead.byml.from_binary(oead.yaz0.decompress(source.read_bytes()))
    entries = {entry["name"]: entry for entry in info["Actors"]}

    for actor_name, values in changes.items():
        entry = entries.get(actor_name)
        if entry is None:
            continue
        for key, value in values.items():
            if key not in entry:
                continue   # cette clé n'existe pas pour cet acteur
            old = entry[key]
            if isinstance(old, (bool, str)):
                entry[key] = value
            else:
                entry[key] = type(old)(value)   # garde S32 / F32...

    dest = Path(mod_dir) / "content" / "Actor"
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / "ActorInfo.product.sbyml"
    out.write_bytes(oead.yaz0.compress(oead.byml.to_binary(info, big_endian=True)))
    return out