# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A window listing every change of the project, before and after."""

from PySide6.QtWidgets import QDialog, QHeaderView, QTreeWidget, QTreeWidgetItem, QVBoxLayout
from PySide6.QtGui import QIcon

from pathlib import Path

from botwlibs.actor import Actor
from botwlibs.names import actor_label, item_to_text

ICONS = Path(__file__).parent.parent / "icons"


def format_value(field, value):
    if value is None:
        return "n/a"
    if field.get("type") == "bool":
        return "yes" if value else "no"
    if field.get("choices") == "items":
        return item_to_text(value)
    return f"{value:g}" if isinstance(value, float) else str(value)


def show_changes(parent, project):
    dialog = QDialog(parent)
    dialog.setWindowTitle("Project changes")
    dialog.setWindowIcon(QIcon(str(ICONS / "changes.png")))
    dialog.resize(900, 450)
    tree = QTreeWidget()
    tree.setHeaderLabels(["Item", "Field", "Original", "New value"])
    tree.setRootIsDecorated(False)
    tree.header().setSectionResizeMode(QHeaderView.ResizeToContents)

    for element in project.elements:
        try:
            actor = Actor(element.type, element.actor)
        except Exception:
            actor = None      # acteur introuvable dans ce dump
        for field_id, new in element.changes.items():
            field, original = {"label": field_id}, None
            if actor is not None:
                try:
                    field = actor.field(field_id)
                    original = actor.get(field_id)
                except KeyError:
                    pass
            QTreeWidgetItem(tree, [actor_label(element.actor), field["label"],
                                   format_value(field, original), format_value(field, new)])

    QVBoxLayout(dialog).addWidget(tree)
    dialog.exec()
