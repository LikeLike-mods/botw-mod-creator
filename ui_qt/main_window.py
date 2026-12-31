# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Entry point of the Qt interface: ``python main_qt.py``."""

import sys

from PySide6.QtWidgets import QApplication

from ui_qt.workspace import Workspace

app = QApplication(sys.argv)
window = Workspace()
window.show()
sys.exit(app.exec())