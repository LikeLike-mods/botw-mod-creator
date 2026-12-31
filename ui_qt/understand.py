# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A window showing the files of an actor as a tree."""

from PySide6.QtWidgets import QDialog, QTreeWidget, QTreeWidgetItem, QVBoxLayout

from botwlibs.anatomy import anatomy


def add_node(parent, node):
    item = QTreeWidgetItem(parent, [node.text, node.detail])
    for child in node.children:
        add_node(item, child)


def show_understand(parent, actor):
    dialog = QDialog(parent)
    dialog.setWindowTitle(f"Understand: {actor.name}")
    dialog.resize(1000, 550)
    tree = QTreeWidget()
    tree.setHeaderLabels(["File or value", "Where / role"])
    tree.setColumnWidth(0, 560)
    add_node(tree, anatomy(actor))
    tree.expandAll()
    QVBoxLayout(dialog).addWidget(tree)
    dialog.show()