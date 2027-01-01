# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""
Entry point of BOTW Mod Creator: opens the main window.

Run it with ``python main.py``.
"""

import sys
import importlib

from PySide6.QtWidgets import QApplication

from pathlib import Path

from ui_qt.welcome import choose_project
from ui_qt.workspace import Workspace

from botwlibs.data import game_paths

if not game_paths.is_configured():
    from ui.setup_dialog import run_setup
    if not run_setup():
        raise SystemExit
    importlib.reload(game_paths)   # relit config.json avant d'importer le reste


app = QApplication(sys.argv)
style = Path(__file__).parent / "ui_qt" / "style.qss"
app.setStyleSheet(style.read_text(encoding="utf-8"))
project = choose_project()

if project is None:
    sys.exit()
    
window = Workspace(project)
window.show()
sys.exit(app.exec())