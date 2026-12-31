# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The "Drops" tab: choose a drop table, edit its items and chances."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QCompleter, QGridLayout, QLabel, QLineEdit,
                               QStackedWidget, QVBoxLayout, QWidget)

from botwlibs.names import is_known_item, item_choices, item_from_text, item_to_text


def drop_tables(actor):
    """``[(table, [line, ...]), ...]``, empty if the actor has no drop table."""
    try:
        header = actor._params("drop").objects["Header"].params
        count = int(getattr(header["TableNum"], "v", header["TableNum"]))
        names = [str(header[f"Table{t:02d}"]) for t in range(1, count + 1)]
    except (KeyError, AttributeError):
        return []
    tables = []
    for name in names:
        lines = []
        for i in range(1, 21):
            try:
                actor.get(f"drop:{name}:{i:02d}:item")
            except KeyError:
                break
            lines.append(f"{i:02d}")
        tables.append((name, lines))
    return tables


def build_drops(actor, element, on_change):
    """Return the Drops page, or None if the actor has no drop table."""
    tables = drop_tables(actor) if "drop" in actor.definition.get("files", {}) else []
    if not tables:
        return None

    page = QWidget()
    column = QVBoxLayout(page)
    choice = QComboBox()
    choice.addItems([name for name, _ in tables])
    column.addWidget(choice)
    stack = QStackedWidget()     # une page par table, une seule visible
    column.addWidget(stack)
    column.addStretch()
    for table, lines in tables:
        stack.addWidget(build_table(actor, element, on_change, table, lines))
    choice.currentIndexChanged.connect(stack.setCurrentIndex)
    return page


def build_table(actor, element, on_change, table, lines):
    """Return the rows of one drop table, with the total of the chances."""
    widget = QWidget()
    grid = QGridLayout(widget)
    grid.setColumnStretch(3, 1)
    total = QLabel()
    chances = {}   # numéro de ligne -> chance actuelle

    def show_total():
        value = sum(chances.values())
        total.setText(f"Total: {value:g} %")
        total.setStyleSheet("color: #8b97b5;" if abs(value - 100) < 0.01 else "color: #ff6b6b;")

    def store(field_id, new, original, label):
        if new == original:
            element.changes.pop(field_id, None)
        else:
            element.changes[field_id] = new
        prefix = field_id.rsplit(":", 1)[0]
        changed = any(f"{prefix}:{kind}" in element.changes for kind in ("item", "chance"))
        label.setStyleSheet("color: #f0a44b; font-weight: bold;" if changed else "")
        on_change()

    for row, number in enumerate(lines):
        item_id = f"drop:{table}:{number}:item"
        chance_id = f"drop:{table}:{number}:chance"
        item_original = actor.get(item_id)
        chance_original = actor.get(chance_id)
        item_value = element.changes.get(item_id, item_original)
        chances[number] = element.changes.get(chance_id, chance_original)

        label = QLabel(f"Item {int(number)}")
        if item_id in element.changes or chance_id in element.changes:
            label.setStyleSheet("color: #f0a44b; font-weight: bold;")

        items = QComboBox()
        items.setEditable(True)
        items.setInsertPolicy(QComboBox.NoInsert)
        items.addItems(item_choices())
        items.completer().setCompletionMode(QCompleter.PopupCompletion)
        items.completer().setFilterMode(Qt.MatchContains)   # « core » trouve Ancient Core
        items.setCurrentText(item_to_text(item_value))
        items.setMinimumWidth(340)

        def item_done(*_, box=items, field_id=item_id, original=item_original,
                      label=label):
            new = item_from_text(box.currentText())
            if new == element.changes.get(field_id, original):
                return
            if new == original or is_known_item(new):
                store(field_id, new, original, label)
            else:                                            # objet inconnu : refusé
                box.setCurrentText(item_to_text(element.changes.get(field_id, original)))

        items.textActivated.connect(item_done)
        items.lineEdit().editingFinished.connect(item_done)

        chance = QLineEdit(f"{chances[number]:g}")
        chance.setFixedWidth(70)

        def chance_done(box=chance, number=number, field_id=chance_id,
                        original=chance_original, label=label):
            text = box.text().strip().replace(",", ".")
            if text == f"{chances[number]:g}":
                return
            try:
                new = original if text == f"{original:g}" else float(text)
                if not 0 <= new <= 100:
                    raise ValueError
            except ValueError:
                box.setText(f"{chances[number]:g}")          # saisie refusée
                return
            chances[number] = new
            store(field_id, new, original, label)
            show_total()

        chance.editingFinished.connect(chance_done)

        grid.addWidget(label, row, 0)
        grid.addWidget(items, row, 1)
        grid.addWidget(chance, row, 2)
        grid.addWidget(QLabel("%"), row, 3)

    grid.addWidget(total, len(lines), 1, 1, 3)
    show_total()
    return widget
