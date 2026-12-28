# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Creating the folder of a mod, in the format of a Cemu graphic pack."""


import re
import shutil

from pathlib import Path


from .data.game_paths import OUTPUT

TITLE_IDS = "00050000101C9300,00050000101C9400,00050000101C9500"

# Noms que Windows interdit pour un dossier
_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def safe_mod_name(name):
    """Turn a mod name into one that can be a folder name and a ``rules.txt`` value.

    Characters Windows does not allow (``< > : " / \\ | ? *``) and control
    characters are replaced by ``_``. Spaces and dots at the ends are removed.
    An empty name becomes ``"MyMod"``.
    """
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")

    if not cleaned:
        cleaned = "MyMod"

    if cleaned.split(".")[0].upper() in _RESERVED:

        cleaned += "_"

    return cleaned



def create_mod_folder(mod_name, description = ""):
    """Create the folder of a mod and its ``rules.txt``.

    The folder is created inside ``OUTPUT`` (see ``game_paths.py``). If a mod
    of the same name was generated before, its ``content/Actor`` folder is
    emptied first, so that objects removed from the project do not stay in
    the mod. Other files of the mod folder are left alone.

    Args:
        mod_name: Name of the mod (made safe by ``safe_mod_name``).
        description: Text shown in Cemu's graphic pack list.

    Returns:
        The ``Path`` of the mod folder.

    Raises:
        ValueError: If ``OUTPUT`` has not been set in ``game_paths.py``.
    """

    if str(OUTPUT) in ("", "."):
        raise ValueError("OUTPUT is not set: edit botwlibs/data/game_paths.py")


    mod_name = safe_mod_name(mod_name)
    mod_dir = OUTPUT / mod_name

    # On ne nettoie que les mods créés par l'outil (ils ont un rules.txt)
    old_actors = mod_dir / "content" / "Actor"
    
    if old_actors.exists() and (mod_dir / "rules.txt").exists():
        shutil.rmtree(old_actors)

    (mod_dir / "content" / "Actor" / "Pack").mkdir(parents = True, exist_ok = True)

    rules = "\n".join([
        "[Definition]",
        f"titleIds = {TITLE_IDS}",
        f"name = {mod_name}",
        f"path = The Legend of Zelda: Breath of the Wild/Mods/{mod_name}",
        f"description = {description}",
        "version = 7",
        "default = false",
    ])

    (mod_dir / "rules.txt").write_text(rules, encoding = "utf-8")
    return mod_dir