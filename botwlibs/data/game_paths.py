# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Folders used by the tool, read from ``config.json`` (made by the setup window).

``GAME``: the ``content`` folder of the base game.
``UPDATE``: the ``content`` folder of the update.
``DLC``: the ``content/0010`` folder of the DLC. Optional: leave it empty if you do not have the DLC.
``OUTPUT``: the folder where the mods are created.
"""

import json
from pathlib import Path

from ..app_dir import app_dir

CONFIG_FILE = app_dir() / "config.json"

def _read():
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

_config = _read()
GAME = Path(_config.get("GAME", ""))
UPDATE = Path(_config.get("UPDATE", ""))
DLC = Path(_config.get("DLC", ""))
OUTPUT = Path(_config.get("OUTPUT", ""))

def _is_set(folder : Path):
    return str(folder) not in ("", ".")

def check(game, update, output, dlc=""):
    """Look for problems in the three folders.

    Returns:
        A list of messages, empty if everything is fine.
    """
    problems = []

    if not _is_set(game):
        problems.append("Game folder is not set.")
    elif not (Path(game) / "Actor").is_dir():
        problems.append(f"Game folder: there is no 'Actor' folder in\n{game}\n"
                        "(choose the 'content' folder).")

    if not _is_set(update):
        problems.append("Update folder is not set.")
    elif not (Path(update) / "Actor" / "Pack").is_dir():
        problems.append(f"Update folder: there is no Actor/Pack in\n{update}\n"
                        "(choose the 'content' folder).")

    if _is_set(dlc) and not any((Path(dlc) / name).is_dir() for name in ("Map", "Pack")):
        problems.append(f"DLC folder: there is no Map or Pack folder in\n{dlc}\n"
                        "(choose the 'content/0010' folder, or leave it empty).")

    if not _is_set(output):
        problems.append("Output folder is not set.")
    else:
        out = Path(output).resolve()
        for label, folder in (("game", game), ("update", update)):
            if _is_set(folder):
                other = Path(folder).resolve()
                if out == other or out.is_relative_to(other) or other.is_relative_to(out):
                    problems.append(f"The output folder must not contain, or be inside, "
                                    f"the {label} folder.")
    return problems


def normalize(folder):
    """If ``folder`` is the parent of a ``content`` folder, return that ``content`` folder."""
    path = Path(folder)
    if not (path / "Actor").is_dir() and (path / "content" / "Actor").is_dir():
        return str(path / "content") 
    return str(folder)


def normalize_dlc(folder):
    """Find the ``content/0010`` folder of the DLC from the folder the user chose."""
    path = Path(folder)
    for candidate in (path, path / "0010", path / "content" / "0010"):
        if (candidate / "Pack").is_dir() or (candidate / "Map").is_dir():
            return str(candidate)
    return str(folder)

def is_configured():
    """``True`` if the three folders currently loaded are valid."""
    return not check(GAME, UPDATE, OUTPUT, DLC)

def save_config(game, update, output, dlc=""):
    """Write the three folders to ``config.json``."""

    data = {"GAME": str(game), "UPDATE": str(update), "DLC": str(dlc), "OUTPUT": str(output)}
    CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")