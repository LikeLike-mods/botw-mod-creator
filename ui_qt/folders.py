# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A window to choose the folders of the game and of the mods."""

from pathlib import Path

from PySide6.QtWidgets import (QDialog, QFileDialog, QGridLayout, QLabel, QLineEdit,
                               QMessageBox, QPushButton)

from botwlibs.data import game_paths

FIELDS = (
    ("GAME", "Game folder (the 'content' folder of the base game)"),
    ("UPDATE", "Update folder (the 'content' folder of the update)"),
    ("DLC", "DLC folder (optional: the 'content/0010' folder of the DLC)"),
    ("OUTPUT", "Output folder (where the mods are created)"),
)


def choose_folders(parent=None):
    """Show the window. Return True if valid folders were saved."""
    dialog = QDialog(parent)
    dialog.setWindowTitle("Folders")
    dialog.setMinimumWidth(640)
    grid = QGridLayout(dialog)
    boxes = {}

    def browse(box):
        folder = QFileDialog.getExistingDirectory(dialog, "Choose a folder", box.text())
        if folder:
            box.setText(folder)

    for row, (key, label) in enumerate(FIELDS):
        current = str(getattr(game_paths, key))
        box = QLineEdit("" if current == "." else current)
        button = QPushButton("Browse…")
        button.setAutoDefault(False)
        button.clicked.connect(lambda _, b=box: browse(b))
        grid.addWidget(QLabel(label), 2 * row, 0, 1, 2)
        grid.addWidget(box, 2 * row + 1, 0)
        grid.addWidget(button, 1 * row + 1, 1)
        boxes[key] = box

    def save():
        values = {key: box.text().strip() for key, box in boxes.items()}
        for key in ("GAME", "UPDATE"):
            if values[key]:
                values[key] = game_paths.normalize(values[key])
        if values["DLC"]:
            values["DLC"] = game_paths.normalize_dlc(values["DLC"])
        for key, value in values.items():
            boxes[key].setText(value)

        problems = game_paths.check(values["GAME"], values["UPDATE"],
                                    values["OUTPUT"], values["DLC"])
        if problems:
            QMessageBox.critical(dialog, "Folders", "\n".join(problems))
            return
        Path(values["OUTPUT"]).mkdir(parents=True, exist_ok=True)
        game_paths.save_config(values["GAME"], values["UPDATE"],
                               values["OUTPUT"], values["DLC"])
        dialog.accept()

    save_button = QPushButton("Save")
    save_button.clicked.connect(lambda _: save())
    grid.addWidget(save_button, 2 * len(FIELDS), 1)

    return dialog.exec() == QDialog.Accepted
