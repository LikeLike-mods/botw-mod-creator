# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A window showing the files of an actor as a tree, with explanations."""

import json
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QLabel, QSplitter, QTreeWidget, QTreeWidgetItem,
                               QVBoxLayout)

from botwlibs.anatomy import anatomy

_FILE = Path(__file__).parent.parent / "botwlibs" / "data" / "explanations.json"
INTRO = ("An actor is one pack of files. Click a line to learn what it is.\n"
         "Values shown are the game's original ones.")


def add_node(parent, node):
    item = QTreeWidgetItem(parent, [node.text, node.detail])
    for child in node.children:
        add_node(item, child)


def explain(item, explanations):
    """Text for a line: its own explanation, or the one of the file that holds it."""
    while item is not None:
        for folder, info in explanations.items():
            if folder in item.text(0):
                return (f"<h3>{info['title']}</h3><p>{info['what']}</p>"
                        f"<p><b>In game:</b> {info['in_game']}</p>")
        item = item.parent()
    return "No explanation for this line yet."


def show_understand(parent, actor):
    explanations = json.loads(_FILE.read_text(encoding="utf-8"))
    dialog = QDialog(parent)
    dialog.setWindowTitle(f"Understand: {actor.name}")
    dialog.resize(1200, 550)

    tree = QTreeWidget()
    tree.setHeaderLabels(["File or value", "Where / role"])
    tree.setColumnWidth(0, 520)
    add_node(tree, anatomy(actor))
    tree.expandAll()

    panel = QLabel(INTRO)
    panel.setWordWrap(True)
    panel.setAlignment(Qt.AlignTop)
    panel.setMargin(10)
    tree.currentItemChanged.connect(
        lambda item, _: panel.setText(explain(item, explanations)) if item else None)

    split = QSplitter()
    split.addWidget(tree)
    split.addWidget(panel)
    split.setSizes([850, 350])
    QVBoxLayout(dialog).addWidget(split)
    dialog.show()