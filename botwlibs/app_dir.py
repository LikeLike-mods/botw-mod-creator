# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The folder where the tool keeps the user's files."""

import sys
from pathlib import Path

def app_dir():
    """Folder of the .exe once built, else the root of the project."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent
