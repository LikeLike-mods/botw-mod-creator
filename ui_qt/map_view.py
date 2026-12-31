# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The map tab: the grid of the game's map, with zoom and drag.

Scene coordinates are the game's: meters, x towards the east, z towards the south.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QGraphicsItem, QGraphicsScene, QGraphicsView

from botwlibs.mapdata import CELL, COLUMNS, X_MIN, Z_MIN
from botwlibs.terrain import RES, Relief


class MapView(QGraphicsView):
    """Drag to move, mouse wheel to zoom."""

    moved = Signal(float, float)   # position (x, z) du jeu sous la souris

    def __init__(self):
        super().__init__()
        scene = QGraphicsScene(self)
        self.setScene(scene)
        self.setBackgroundBrush(QColor("#141b2d"))
        self.setRenderHint(QPainter.Antialiasing)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)   # zoom sous la souris
        self.fitted = False
        self.relief = None      # image du relief, créée à la première demande
        self.marker = []        # repère de « Go to »
        self.grid = []
        self.viewport().setMouseTracking(True)
        self.draw_grid(scene)

    def draw_grid(self, scene):
        """Draw the 10 x 8 squares and their names."""
        pen = QPen(QColor("#2c3a5c"))
        pen.setCosmetic(True)               # trait fin quel que soit le zoom
        for i, column in enumerate(COLUMNS):
            for row in range(8):
                x, z = X_MIN + i * CELL, Z_MIN + row * CELL
                self.grid.append(scene.addRect(x, z, CELL, CELL, pen))
                name = scene.addSimpleText(f"{column}-{row + 1}")
                name.setBrush(QColor("#4a5a80"))
                name.setScale(8)            # la scène est en mètres
                name.setPos(x + 40, z + 30)

    def show_relief(self, on):
        """Show or hide the relief under the grid."""
        if on and self.relief is None:
            rgb = Relief().rgb
            height, width = rgb.shape[:2]
            image = QImage(rgb.tobytes(), width, height, width * 3, QImage.Format_RGB888)
            self.relief = self.scene().addPixmap(QPixmap.fromImage(image))
            self.relief.setScale(RES)              # mètres par pixel
            self.relief.setPos(X_MIN, Z_MIN)
            self.relief.setZValue(-1)              # sous la grille et les points
        if self.relief is not None:
            self.relief.setVisible(on)
        pen = QPen(QColor("#9a9a9a" if on else "#2c3a5c"))
        pen.setCosmetic(True)
        for square in self.grid:
            square.setPen(pen)

    def go_to(self, x, z):
        """Center the view on a position and mark it."""
        for item in self.marker:
            self.scene().removeItem(item)
        pen = QPen(QColor("#ffff00"), 2)
        self.marker = [self.scene().addEllipse(-9, -9, 18, 18, pen),
                       self.scene().addLine(-14, 0, 14, 0, pen),
                       self.scene().addLine(0, -14, 0, 14, pen)]
        for item in self.marker:
            item.setFlag(QGraphicsItem.ItemIgnoresTransformations)
            item.setPos(x, z)
        zoom = self.transform().m11()
        if zoom < 0.25:
            self.scale(0.25 / zoom, 0.25 / zoom)
        self.centerOn(x, z)

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        point = self.mapToScene(event.position().toPoint())
        self.moved.emit(point.x(), point.y())

    def showEvent(self, event):
        super().showEvent(event)
        if not self.fitted:                 # la taille n'est connue qu'à l'affichage
            self.fitInView(self.scene().sceneRect(), Qt.KeepAspectRatio)
            self.fitted = True

    def wheelEvent(self, event):
        factor = 1.25 if event.angleDelta().y() > 0 else 0.8
        zoom = self.transform().m11() * factor      # pixels par mètre
        if 0.01 <= zoom <= 3:
            self.scale(factor, factor)