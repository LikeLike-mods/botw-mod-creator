# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Reading the objects of the map (``Map/MainField``).

The map is a grid of 10 columns (A to J, west to east) and 8 rows (1 to 8,
north to south) of squares of 1000 m. Each square has two files:

* ``<unit>_Dynamic.smubin``: things you can touch (trees, plants, rocks...),
  a normal file of the game's ``Map/MainField/<unit>`` folder;
* ``<unit>_Static.smubin``: fixed objects and invisible logic, stored inside
  ``Pack/TitleBG.pack``.

Both are Yaz0-compressed BYML files with a list ``Objs``. The position of the
map is in meters, x towards the east and z towards the south.
"""

from typing import NamedTuple

import oead

from .paths import find_file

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


def all_units():
    """Return the names of the 80 squares of the map, row by row."""
    return [f"{c}-{r}" for r in ROWS for c in COLUMNS]


def _num(value):
    """Plain number from an oead number (``F32``, ``U32``...)."""
    return getattr(value, "v", value)


# TitleBG.pack est gros : on ne l'ouvre qu'une fois, au premier besoin
_title_bg = {"sarc": None, "names": {}, "tried": False}


def _static_bytes(unit):
    """Raw bytes of ``<unit>_Static.smubin`` from ``TitleBG.pack``, or ``None``."""
    pack = _title_bg
    if not pack["tried"]:
        pack["tried"] = True
        path = find_file("Pack/TitleBG.pack")
        if path is not None:
            pack["sarc"] = oead.Sarc(path.read_bytes())
            pack["names"] = {f.name.rsplit("/", 1)[-1]: f.name
                             for f in pack["sarc"].get_files()}
    real_name = pack["names"].get(f"{unit}_Static.smubin")
    if real_name is None:
        return None
    return bytes(pack["sarc"].get_file(real_name).data)


def read_unit(unit, kind):
    """Read every object of one square.

    Args:
        unit: Square name, e.g. ``"A-1"``.
        kind: ``"Dynamic"`` or ``"Static"``.

    Returns:
        A list of ``MapObject`` (empty if the file does not exist).
    """
    if kind == "Dynamic":
        path = find_file(f"Map/MainField/{unit}/{unit}_Dynamic.smubin")
        raw = path.read_bytes() if path is not None else None
    else:
        raw = _static_bytes(unit)
    if raw is None:
        return []

    data = oead.byml.from_binary(oead.yaz0.decompress(raw))
    objects = []
    for obj in data["Objs"]:
        try:
            x, y, z = (float(_num(v)) for v in obj["Translate"])
            objects.append(MapObject(str(obj["UnitConfigName"]), x, y, z,
                                     unit, kind, int(_num(obj["HashId"]))))
        except (KeyError, ValueError):
            continue   # objet sans position lisible : on l'ignore
    return objects