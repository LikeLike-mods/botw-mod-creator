# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""
Entry point of BOTW Mod Creator: opens the main window.

Run it with ``python main.py``.
"""

import importlib

from botwlibs.data import game_paths

if not game_paths.is_configured():
    from ui.setup_dialog import run_setup
    if not run_setup():
        raise SystemExit
    importlib.reload(game_paths)   # relit config.json avant d'importer le reste


from ui.main_window import App

App().mainloop()