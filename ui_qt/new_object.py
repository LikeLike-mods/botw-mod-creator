# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The "New object" tab: choose a type, which unlocks the list of objects."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QCompleter, QFormLayout, QGroupBox, QLabel,
                               QVBoxLayout, QWidget)

from botwlibs.actor_types import all_types
from botwlibs.data.game_paths import UPDATE
from botwlibs.names import actor_label


def actor_names(definition):
    """Names of the actors of a type, from the packs of the update."""
    prefixes = definition["prefix"]
    if isinstance(prefixes, str):
        prefixes = [prefixes]
    folder = UPDATE / "Actor" / "Pack"
    return sorted({p.stem for x in prefixes for p in folder.glob(f"{x}*.sbactorpack")})


class NewObjectPage(QWidget):
    """``on_chosen(definition, actor name)`` is called once an object is chosen."""

    def __init__(self, on_chosen):
        super().__init__()
        self.types = all_types()

        self.type_box = QComboBox()
        self.type_box.setPlaceholderText("Choose a type…")
        self.type_box.addItems([t["label"] for t in self.types])
        self.type_box.setCurrentIndex(-1)

        self.object_box = QComboBox()
        self.object_box.setEditable(True)
        self.object_box.setInsertPolicy(QComboBox.NoInsert)
        self.object_box.completer().setCompletionMode(QCompleter.PopupCompletion)
        self.object_box.completer().setFilterMode(Qt.MatchContains)
        self.object_box.setEnabled(False)          # verrouillé sans type

        form = QFormLayout()
        form.addRow("Type of object:", self.type_box)
        form.addRow("Object:", self.object_box)

        locked = QGroupBox("Values")
        inside = QVBoxLayout(locked)
        inside.addWidget(QLabel("Locked: choose a type, then an object."), 0, Qt.AlignCenter)
        locked.setEnabled(False)

        column = QVBoxLayout(self)
        column.addLayout(form)
        column.addWidget(locked, 1)

        self.on_chosen = on_chosen
        self.type_box.currentIndexChanged.connect(self.unlock)
        self.object_box.textActivated.connect(self.choose)

    def unlock(self, index):
        """Fill the list of objects of the chosen type."""
        self.object_box.clear()
        for name in actor_names(self.types[index]):
            self.object_box.addItem(actor_label(name), name)
        self.object_box.setCurrentIndex(-1)
        self.object_box.setEnabled(True)
        self.object_box.lineEdit().setPlaceholderText("Type to search…")
        self.object_box.setFocus()

    def choose(self, text):
        row = self.object_box.findText(text)
        if row >= 0:
            self.on_chosen(self.types[self.type_box.currentIndex()],
                           self.object_box.itemData(row))
