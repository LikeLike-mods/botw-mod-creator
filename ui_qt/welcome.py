# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The welcome screen: recent projects, new project, open a project."""

from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (QDialog, QFileDialog, QHBoxLayout, QInputDialog, QListWidget,
                               QListWidgetItem, QMessageBox, QPushButton, QToolButton, QVBoxLayout,
                               QLabel, QWidget)

from core.project import Project, PROJECTS_DIR
from core.version import VERSION

from ui_qt.folders import choose_folders

ICONS = Path(__file__).parent.parent / "icons"


def choose_project(parent=None):
    """Show the welcome screen. Return the chosen ``Project``, or None if it is closed."""
    dialog = QDialog(parent)
    dialog.setWindowIcon(QIcon(str(ICONS / "b_logo")))
    dialog.setWindowTitle(f"BOTW Mod Creator {VERSION}")
    dialog.resize(720, 380)
    chosen = []

    def done(project):
        chosen.append(project)
        dialog.accept()

    def load(path):
        try:
            done(Project.load(path))
        except Exception as e:
            QMessageBox.critical(dialog, "Error", f"Cannot open this project:\n{e}")

    recent = QListWidget()
    recent.setFixedWidth(260)
    files = sorted(PROJECTS_DIR.glob("*.json"),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    for path in files:
        item = QListWidgetItem(path.stem)
        item.setData(Qt.UserRole, str(path))
        item.setToolTip(str(path))
        item.setSizeHint(QSize(0, 40))
        recent.addItem(item)
    recent.itemClicked.connect(lambda item: load(item.data(Qt.UserRole)))

    def new_project():
        name, ok = QInputDialog.getText(dialog, "New project", "Project name:")
        if not ok or not name.strip():
            return
        project = Project(name.strip())
        if project.default_path().exists():     # ne pas écraser un projet existant
            QMessageBox.warning(dialog, "New project", "A project with this name already exists.")
            return
        done(project)

    def open_file():
        path, _ = QFileDialog.getOpenFileName(dialog, "Open project", str(PROJECTS_DIR),
                                              "Project (*.json)")
        if path:
            load(path)

    def folders():
        if choose_folders(dialog):
            QMessageBox.information(dialog, "Folders",
                                    "Saved. Restart the tool to use the new folders.")

    
    # Main layout
    row = QHBoxLayout(dialog)

    # Recent projects section
    recent_layout = QVBoxLayout()

    title = QLabel("Projects :")

    recent_layout.addWidget(title)
    recent_layout.addWidget(recent)

    row.addLayout(recent_layout)

    # Right side
    right = QVBoxLayout()
    row.addLayout(right, 1)

    # Logo
    logo = QLabel()
    pixmap = QPixmap(str(ICONS / "botw_mod_creator_logo.png"))
    logo.setPixmap(pixmap.scaled(
        600, 300,
        Qt.KeepAspectRatio,
        Qt.SmoothTransformation
    ))
    logo.setAlignment(Qt.AlignCenter)

    right.addWidget(logo)
    right.addStretch()

    # Buttons
    buttons = QHBoxLayout()

    for text, action, icon_name in (
        ("New project", new_project, "add"),
        ("Open project", open_file, "folder"),
        ("Game folders", folders, "setting")
    ):
        button = QToolButton()
        button.setText(text)
        button.setIcon(QIcon(str(ICONS / f"{icon_name}.png")))
        button.setIconSize(QSize(32, 32))
        button.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        button.setAutoRaise(False)
        button.setMinimumSize(110, 85)
        button.clicked.connect(lambda _, a=action: a())

        buttons.addWidget(button)

    right.addLayout(buttons)
    right.addStretch()

    dialog.exec()
    return chosen[0] if chosen else None
