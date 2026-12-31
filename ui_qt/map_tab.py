# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The map tab: the object types on the left, the map with their points on the right."""

from collections import Counter, defaultdict

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QGraphicsItem, QGraphicsRectItem,
                               QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QPushButton, QVBoxLayout, QWidget)

from botwlibs.actor_types import type_of
from botwlibs.mapdata import CELL, COLUMNS, X_MIN, Z_MIN, all_units, read_unit
from botwlibs.names import actor_label
from ui_qt.map_view import MapView

MAX_POINTS = 8000
COLORS = ["#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4",
          "#46f0f0", "#f032e6", "#bcf60c", "#ffe119", "#fabebe"]


class MapTab(QWidget):
    def __init__(self, on_edit):
        """``on_edit(actor name)`` is called by the Edit button."""
        super().__init__()
        self.selected = None     # dernier objet cliqué
        self.index = {}      # type de fichier -> {nom d'acteur: [MapObject]}
        self.queue = []      # (carré, type de fichier) qui restent à lire
        self.points = []     # points affichés sur la carte

        self.boxes = {}
        left = QVBoxLayout()
        for kind in ("Dynamic", "Static"):
            box = QCheckBox(kind)
            box.setChecked(kind == "Dynamic")
            box.toggled.connect(lambda on, k=kind: self.on_kind(k, on))
            left.addWidget(box)
            self.boxes[kind] = box
        self.relief = QCheckBox("Relief (terrain heights)")
        self.relief.toggled.connect(self.on_relief)
        left.addWidget(self.relief)
        self.goto = QLineEdit()
        self.goto.setPlaceholderText("Go to: x z   (then Enter)")
        self.goto.returnPressed.connect(self.go_to)
        left.addWidget(self.goto)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search… (Ctrl+click for several)")
        self.types = QListWidget()
        self.types.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.status = QLabel()
        for widget in (self.search, self.types, self.status):
            left.addWidget(widget)
        self.info = QLabel("Click a point for details")
        self.info.setWordWrap(True)
        self.edit = QPushButton("Edit this actor")
        self.edit.setEnabled(False)
        self.edit.clicked.connect(lambda _: on_edit(self.selected.name))
        left.addWidget(self.info)
        left.addWidget(self.edit)

        panel = QWidget()
        panel.setLayout(left)
        panel.setFixedWidth(320)
        self.view = MapView()
        row = QHBoxLayout(self)
        row.addWidget(panel)
        right = QVBoxLayout()
        right.addWidget(self.view, 1)
        self.position = QLabel(" ")
        right.addWidget(self.position)
        row.addLayout(right, 1)
        self.view.moved.connect(self.show_position)

        self.search.textChanged.connect(self.filter_types)
        self.types.itemSelectionChanged.connect(self.draw_points)
        self.view.scene().selectionChanged.connect(self.show_info)

        self.timer = QTimer(self)               # lit un carré à la fois, sans bloquer
        self.timer.timeout.connect(self.load_next)
        self.request("Dynamic")

    # ---------- lecture ----------
    def request(self, kind):
        """Start reading the files of one kind (once)."""
        if kind in self.index:
            return
        self.index[kind] = defaultdict(list)
        self.queue += [(unit, kind) for unit in all_units()]
        self.timer.start(1)

    def load_next(self):
        if not self.queue:
            self.timer.stop()
            self.refresh_types()
            self.status.setText("Loaded")
            return
        unit, kind = self.queue.pop(0)
        try:
            for obj in read_unit(unit, kind):
                self.index[kind][obj.name].append(obj)
        except Exception as e:
            print(f"Map {unit} ({kind}): {e}")
        if len(self.queue) % 10 == 0:
            self.status.setText(f"Loading… {len(self.queue)} files left")
            self.refresh_types()

    def on_kind(self, kind, on):
        if on:
            self.request(kind)
        self.refresh_types()
        self.draw_points()

    def active(self):
        return [self.index[k] for k, box in self.boxes.items()
                if box.isChecked() and k in self.index]

    # ---------- liste ----------
    def refresh_types(self):
        """Fill the list with the object types, the most common first."""
        selected = {item.data(Qt.UserRole) for item in self.types.selectedItems()}
        total = Counter()
        for index in self.active():
            total.update({name: len(objs) for name, objs in index.items()})
        self.types.blockSignals(True)
        self.types.clear()
        for name, count in total.most_common():
            item = QListWidgetItem(f"{actor_label(name)}  x{count}")
            item.setData(Qt.UserRole, name)
            self.types.addItem(item)
            item.setSelected(name in selected)
        self.types.blockSignals(False)
        self.filter_types(self.search.text())

    def filter_types(self, text):
        for row in range(self.types.count()):
            item = self.types.item(row)
            item.setHidden(text.lower() not in item.text().lower())

    # ---------- points ----------
    def draw_points(self):
        scene = self.view.scene()
        for point in self.points:
            scene.removeItem(point)
        self.points = []

        found = []
        for number, item in enumerate(self.types.selectedItems()):
            color = COLORS[number % len(COLORS)]
            item.setForeground(QColor(color))
            for index in self.active():
                found += [(obj, color) for obj in index.get(item.data(Qt.UserRole), [])]
        for row in range(self.types.count()):          # les autres reprennent leur couleur
            item = self.types.item(row)
            if not item.isSelected():
                item.setForeground(QBrush())

        step = max(1, -(-len(found) // MAX_POINTS))    # trop de points : un sur « step »
        for obj, color in found[::step]:
            point = QGraphicsRectItem(-3, -3, 6, 6)
            point.setPen(QPen(Qt.NoPen))
            point.setBrush(QColor(color))
            point.setFlag(QGraphicsItem.ItemIgnoresTransformations)   # taille fixe à l'écran
            point.setPos(obj.x, obj.z)
            point.setData(0, obj)                       # relu au clic
            point.setFlag(QGraphicsItem.ItemIsSelectable)
            scene.addItem(point)
            self.points.append(point)
        shown = f" (1 point out of {step})" if step > 1 else ""
        self.status.setText(f"{len(found)} objects{shown}")

    # ---------- relief et position ----------
    def on_relief(self, on):
        try:
            self.view.show_relief(on)
        except Exception as e:
            self.relief.setChecked(False)
            self.status.setText(f"Relief: {e}")

    def go_to(self):
        parts = self.goto.text().replace(",", " ").split()
        try:
            x, z = float(parts[0]), float(parts[1])
        except (IndexError, ValueError):
            self.status.setText("Type two numbers, x then z. For example: -880 1805")
            return
        self.view.go_to(x, z)

    def show_position(self, x, z):
        column, row = int((x - X_MIN) // CELL), int((z - Z_MIN) // CELL)
        inside = 0 <= column < 10 and 0 <= row < 8
        square = f"{COLUMNS[column]}-{row + 1}" if inside else "outside"
        self.position.setText(f"x = {x:.0f}   z = {z:.0f}   square {square}")

    # ---------- clic ----------
    def show_info(self):
        """Show the details of the clicked point."""
        clicked = self.view.scene().selectedItems()
        if not clicked:
            return
        obj = clicked[0].data(0)
        self.selected = obj
        used = Counter(getattr(other, "drop_table", "") or "not set"
                       for index in self.active() for other in index.get(obj.name, []))
        lines = "\n".join(f"  {table}: {count}" for table, count in used.most_common())
        self.info.setText(
            f"{actor_label(obj.name)}\n"
            f"x = {obj.x:.1f}   y = {obj.y:.1f}   z = {obj.z:.1f}\n"
            f"square {obj.unit} ({obj.kind})\nHashId {obj.hash_id}\n\n"
            f"Drop table: {getattr(obj, 'drop_table', '') or 'not set'}\n"
            f"All copies of this actor:\n{lines}")
        self.edit.setEnabled(type_of(obj.name) is not None)