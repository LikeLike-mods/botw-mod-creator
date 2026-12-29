# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Reading the objects of the map (``Map/MainField``).

The map is a grid of 10 columns (A to J, west to east) and 8 rows (1 to 8,
north to south) of squares of 1000 m. Each square has two files:

* ``<unit>_Dynamic.smubin``: a normal file of the ``Map/MainField/<unit>`` folder;
* ``<unit>_Static.smubin``: inside ``Pack/TitleBG.pack``.

With the DLC installed the game uses the DLC's own copies instead: the Dynamic file
in the DLC's ``Map`` folder, and the Static file in its ``Pack/AocMainField.pack``
(which only has the squares the DLC changed). The tool does the same when a DLC
folder is set. Both are Yaz0-compressed BYML files with a list ``Objs``.
Positions are in meters, x towards the east and z towards the south.
"""

from typing import NamedTuple

import oead

from .data.game_paths import DLC
from .paths import find_file, find_map_file

COLUMNS = "ABCDEFGHIJ"   # colonnes : A (ouest) -> J (est)
ROWS = range(1, 9)       # lignes : 1 (nord) -> 8 (sud)
CELL = 1000              # taille d'un carré, en mètres
X_MIN, Z_MIN = -5000, -4000


class MapObject(NamedTuple):
    """One object placed on the map."""
    name: str      # nom d'acteur, ex. "Enemy_Giant_Senior"
    x: float
    y: float
    z: float
    unit: str      # carré de la carte, ex. "A-1"
    kind: str      # "Dynamic" ou "Static"
    hash_id: int
    drop_table: str = ""   # table de drop de cet exemplaire


def all_units():
    """Return the names of the 80 squares of the map, row by row."""
    return [f"{c}-{r}" for r in ROWS for c in COLUMNS]


def _num(value):
    """Plain number from an oead number (``F32``, ``U32``...)."""
    return getattr(value, "v", value)


_packs = {}   # "dlc" / "title" -> {"sarc": ..., "names": {short name: full name}}


def _pack_index(key, path):
    """Open a pack once and index the files it contains by their short name."""
    
    if key not in _packs:
        entry = {"sarc": None, "names": {}}
        if path is not None and path.exists():
            sarc = oead.Sarc(path.read_bytes())
            entry = {"sarc": sarc,
                     "names": {f.name.rsplit("/", 1)[-1]: f.name for f in sarc.get_files()}}
        _packs[key] = entry
    return _packs[key]


def _static_bytes(unit):
    """Raw bytes of ``<unit>_Static.smubin`` and whether it comes from the DLC."""

    wanted = f"{unit}_Static.smubin"
    has_dlc = str(DLC) not in ("", ".")
    dlc_pack = DLC / "Pack" / "AocMainField.pack" if has_dlc else None
    for key, path, from_dlc in (("dlc", dlc_pack, True),
                                ("title", find_file("Pack/TitleBG.pack"), False)):
        entry = _pack_index(key, path)
        real_name = entry["names"].get(wanted)
        if real_name is not None:
            return bytes(entry["sarc"].get_file(real_name).data), from_dlc
    return None, False


def unit_source(unit, kind):
    """Raw (Yaz0-compressed) bytes of a map file, and whether it comes from the DLC.

    Returns:
        ``(bytes, from_dlc)``; ``bytes`` is ``None`` if the file does not exist.
    """
    if kind == "Dynamic":
        path, from_dlc = find_map_file(f"Map/MainField/{unit}/{unit}_Dynamic.smubin")
        return (path.read_bytes() if path is not None else None), from_dlc
    return _static_bytes(unit)


def read_unit(unit, kind):
    """Read every object of one square.

    Args:
        unit: Square name, e.g. ``"A-1"``.
        kind: ``"Dynamic"`` or ``"Static"``.

    Returns:
        A list of ``MapObject`` (empty if the file does not exist).
    """
    raw, _ = unit_source(unit, kind)
    if raw is None:
        return []

    data = oead.byml.from_binary(oead.yaz0.decompress(raw))
    objects = []
    for obj in data["Objs"]:
        try:
            x, y, z = (float(_num(v)) for v in obj["Translate"])
            try:
                table = str(obj["!Parameters"]["DropTable"])
            except KeyError:
                table = ""
            objects.append(MapObject(str(obj["UnitConfigName"]), x, y, z,
                                     unit, kind, int(_num(obj["HashId"])), table))
        except (KeyError, ValueError):
            continue   # objet sans position lisible : on l'ignore
    return objects