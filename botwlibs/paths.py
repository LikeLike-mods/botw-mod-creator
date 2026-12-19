# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""
Locating game files inside the user's game dump.

The paths of the dump are set in ``botwlibs/data/game_paths.py``.
"""


from pathlib import Path
from .data.game_paths import GAME, UPDATE


def find_file(relative_path):
    """
    Find a game file from its path relative to the game's ``content`` folder.

    The update is searched first and the base game second, because the
    update overrides the files of the base game.

    >>> Args:
        relative_path: For example ``"Actor/Pack/Weapon_Sword_001.sbactorpack"``.

    >>> Returns:
        The full ``Path`` of the file, or ``None`` if it exists in neither folder.
    """
    for base in (UPDATE, GAME):
        canditate = base / relative_path
        if canditate.exists():
            return canditate
    return None