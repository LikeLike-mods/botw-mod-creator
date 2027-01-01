# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""
Entry point of BOTW Mod Creator.

Run it with ``python main.py``.
"""

import importlib
import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from botwlibs.data import game_paths
from ui_qt.folders import choose_folders

ROOT = Path(__file__).parent

app = QApplication(sys.argv)
app.setStyleSheet((ROOT / "ui_qt" / "style.qss").read_text(encoding="utf-8"))
app.setWindowIcon(QIcon(str(ROOT / "icons" / "b_logo.png")))

if not game_paths.is_configured():
    if not choose_folders():
        sys.exit()
    importlib.reload(game_paths)   # relit config.json avant d'importer le reste

# importés après la configuration : ils lisent les dossiers à l'import
from ui_qt.welcome import choose_project
from ui_qt.workspace import Workspace

project = choose_project()
if project is None:
    sys.exit()

window = Workspace(project)
window.show()
sys.exit(app.exec())