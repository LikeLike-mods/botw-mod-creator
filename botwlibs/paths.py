# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""
Locating game files inside the user's game dump.

The paths of the dump are set in ``config.json`` (see ``data/game_paths.py``).
"""

from .data.game_paths import GAME, UPDATE, DLC


def find_file(relative_path):
    """
    Find a game file from its path relative to the game's ``content`` folder.

    The update is searched first and the base game second, because the
    update overrides the files of the base game.

    Args:
        relative_path: For example ``"Actor/Pack/Weapon_Sword_001.sbactorpack"``.

    Returns:
        The full ``Path`` of the file, or ``None`` if it exists in neither folder.
    """
    for base in (UPDATE, GAME):
        candidate = base / relative_path
        if candidate.exists():
            return candidate
    return None


def find_map_file(relative_path):
    """Find a map file (``Map/MainField/...``), preferring the DLC's own copy.

    With the DLC installed, the game reads the maps from the DLC's ``Map`` folder,
    which has a slightly different version of each file (more objects).

    Returns:
        ``(path, from_dlc)``. ``path`` is ``None`` if no copy exists.
    """
    if str(DLC) not in ("", "."):
        candidate = DLC / relative_path
        if candidate.exists():
            return candidate, True
    return find_file(relative_path), False