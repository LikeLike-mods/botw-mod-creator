# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Creating the folder of a mod, in the format of a Cemu graphic pack."""

from pathlib import Path
from .data.game_paths import OUTPUT

TITLE_IDS = "00050000101C9300,00050000101C9400,00050000101C9500"


def create_mod_folder(mod_name, description = ""):
    """Create the folder of a mod and its ``rules.txt``.

        The folder is created inside ``OUTPUT`` (see ``game_paths.py``). The
        ``rules.txt`` file is what lets Cemu list the mod as a graphic pack.

        Args:
            mod_name: Name of the mod (also the folder name).
            description: Text shown in Cemu's graphic pack list.

        Returns:
            The ``Path`` of the mod folder.
    """    
    mod_dir = OUTPUT / mod_name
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