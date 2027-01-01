# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The page that shows one element: a title, then one tab per group of fields."""

from PySide6.QtWidgets import (QCheckBox, QComboBox, QGridLayout, QLabel, QLineEdit,
                               QTabWidget, QVBoxLayout, QWidget, QPushButton, QHBoxLayout)

from PySide6.QtCore import Qt

from ui_qt.drops import build_drops
from ui_qt.understand import show_understand
from ui_qt.model_view import build_preview

from botwlibs.actor import Actor
from botwlibs.names import actor_label


def gray(text):
    label = QLabel(text)
    label.setStyleSheet("color: #8b97b5;")
    return label


def input_for(field, value, original, commit):
    """The widget that fits the type of a field; ``commit`` receives each new value."""
    if field["type"] == "bool":
        widget = QCheckBox()
        widget.setChecked(bool(value))
        widget.toggled.connect(commit)
    elif field.get("options"):
        widget = QComboBox()
        widget.addItems(field["options"])
        widget.setCurrentText(str(value))
        widget.setFixedWidth(260)
        widget.textActivated.connect(commit)
    else:
        widget = QLineEdit(str(value))
        widget.setFixedWidth(120)
        last = [value]   # dernière valeur acceptée

        def number_done():
            text = widget.text().strip().replace(",", ".")
            try:
                if text == str(original):
                    new = original
                else:
                    new = int(text) if field["type"] == "int" else float(text)
                    if not field["min"] <= new <= field["max"]:
                        raise ValueError
            except ValueError:
                widget.setText(str(last[0]))   # saisie refusée
                return
            last[0] = new
            widget.setText(str(new))
            commit(new)

        widget.editingFinished.connect(number_done)
    return widget


def mark(label, changed):
    """Color the name of a field that is changed."""
    label.setStyleSheet("color: #f0a44b; font-weight: bold;" if changed else "")


def build_editor(element, on_change):
    """Return the page of an element; ``on_change`` is called after each change."""
    actor = Actor(element.type, element.actor)

    page = QWidget()
    column = QVBoxLayout(page)
    title = QLabel(actor_label(element.actor))
    title.setStyleSheet("font-size: 16pt; font-weight: bold;")
    column.addWidget(title)
    column.addWidget(QLabel(f"Type of object: {actor.definition['label']}"))
    button = QPushButton("Understand")
    button.setFixedWidth(130)
    button.clicked.connect(lambda: show_understand(page, actor))
    column.addWidget(button)

    tabs = QTabWidget()
    middle = QHBoxLayout()
    middle.addWidget(tabs, 1)
    middle.addWidget(build_preview(actor), 0, Qt.AlignTop)
    column.addLayout(middle)
    grids = {}   # groupe -> grille de son onglet

    for field in actor.definition["fields"]:
        if field.get("file") == "drop":
            continue
        try:
            original = actor.get(field["id"])
        except KeyError:
            continue

        group = field.get("group", "General")
        if group not in grids:
            tab = QWidget()
            outer = QVBoxLayout(tab)
            grid = QGridLayout()
            grid.setColumnMinimumWidth(0, 220)
            grid.setColumnStretch(2, 1)
            outer.addLayout(grid)
            outer.addStretch()
            tabs.addTab(tab, group)
            grids[group] = grid

        grid = grids[group]
        row = grid.rowCount()
        value = element.changes.get(field["id"], original)
        name = QLabel(field["label"])
        mark(name, field["id"] in element.changes)

        def commit(new, field_id=field["id"], original=original, name=name):
            if new == original:
                element.changes.pop(field_id, None)
            else:
                element.changes[field_id] = new
            mark(name, field_id in element.changes)
            on_change()

        grid.addWidget(name, row, 0)
        grid.addWidget(input_for(field, value, original, commit), row, 1)
        grid.addWidget(gray(f"original: {original}"), row, 2)
        grid.addWidget(gray(field.get("description", "")), row + 1, 0, 1, 3)

    drops = build_drops(actor, element, on_change)
    if drops is not None:
        tabs.addTab(drops, "Drops")

    return page