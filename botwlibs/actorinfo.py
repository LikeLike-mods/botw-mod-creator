import oead
from pathlib import Path

from .paths import find_file


def info_key(field):
    """Clé ActorInfo d'un champ : section (1re lettre en minuscule) + paramètre."""
    if "info_key" in field:
        return field["info_key"]
    section = field["section"]
    return section[0].lower() + section[1:] + field["param"]


def write_actorinfo(mod_dir, changes):
    """Écrit ActorInfo.product.sbyml dans le mod.

    changes : {nom_acteur: {clé_info: valeur}}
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