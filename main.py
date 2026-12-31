# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""
Entry point of BOTW Mod Creator: opens the main window.

Run it with ``python main.py``.
"""

import sys

from PySide6.QtWidgets import QApplication

from pathlib import Path

from ui_qt.welcome import choose_project
from ui_qt.workspace import Workspace

from botwlibs.data import game_paths

if not game_paths.is_configured():
    raise SystemExit("Set the folders first: run python main.py")


app = QApplication(sys.argv)
style = Path(__file__).parent / "ui_qt" / "style.qss"
app.setStyleSheet(style.read_text(encoding="utf-8"))
project = choose_project()

if project is None:
    sys.exit()
    
window = Workspace(project)
window.show()
sys.exit(app.exec())