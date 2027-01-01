# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The workspace: the elements of the project as cards, and the left tool bar."""

from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QListWidget, QListWidgetItem, QMainWindow,
                               QMenu, QMessageBox, QTabBar, QTabWidget, QToolBar, QPushButton,
                               QInputDialog)

from botwlibs.actor_types import all_types
from botwlibs.names import actor_label
from botwlibs.actor_types import all_types, type_of

from core.project import Element
from core.version import VERSION
from core.generator import generate

from ui_qt.editor import build_editor
from ui_qt.new_object import NewObjectPage
from ui_qt.cards import CARD_SIZE, make_card
from ui_qt.changes import show_changes
from ui_qt.map_tab import MapTab


ICONS = Path(__file__).parent.parent / "icons"


def set_icon(action, name):
    """Use icons/<name>.svg or .png if it exists, else keep the text."""
    for ext in (".svg", ".png"):
        path = ICONS / f"{name}{ext}"
        if path.exists():
            action.setIcon(QIcon(str(path)))
            return



class Workspace(QMainWindow):
    """Main window of the Qt interface."""

    def __init__(self, project):
        super().__init__()
        self.resize(1100, 650)
        self.setWindowIcon(QIcon(str(ICONS / "b_logo")))
        self.build_cards()
        self.build_bar()
        QShortcut(QKeySequence.Save, self).activated.connect(self.save_project)
        self.project = project
        self.refresh_cards()
        self.set_dirty(False)

    def build_cards(self):
        """Create the tabs; the first one holds the grid of cards."""
        self.cards = QListWidget()
        self.cards.setViewMode(QListWidget.IconMode)    # en grille
        self.cards.setResizeMode(QListWidget.Adjust)    # suit la taille de la fenêtre
        self.cards.setMovement(QListWidget.Static)      # cartes non déplaçables
        self.cards.setSpacing(8)
        self.cards.setObjectName("cards")
        self.cards.itemDoubleClicked.connect(self.open_element)

        self.tabs = QTabWidget()
        self.tabs.addTab(self.cards, "Workspace")
        self.tabs.setTabsClosable(True)
        self.tabs.tabBar().setTabButton(0, QTabBar.RightSide, None)
        self.tabs.tabCloseRequested.connect(self.tabs.removeTab)
        self.setCentralWidget(self.tabs)

        button = QPushButton("Generate mod")
        button.clicked.connect(self.generate_mod)
        self.tabs.setCornerWidget(button)

    def build_bar(self):
        """Create the tool bar on the left."""
        bar = QToolBar()
        bar.setMovable(False)
        bar.setIconSize(QSize(28, 28))
        self.addToolBar(Qt.LeftToolBarArea, bar)

        add = bar.addAction("+")
        set_icon(add, "add")
        add.setToolTip("Add")
        menu = QMenu(self)
        entry = menu.addAction("Modify existing object")
        set_icon(entry, "modifing_existing_object")
        entry.triggered.connect(lambda _: self.new_object())
        button = bar.widgetForAction(add)
        add.triggered.connect(
            lambda: menu.exec(button.mapToGlobal(button.rect().topRight())))

        for icon, tip, handler in (
                ("Edit", "Edit", self.edit_selected),
                ("Delete", "Remove", self.remove_selected),
                ("Map", "Map", self.open_map),
                ("Changes", "Show changes", lambda: show_changes(self, self.project)),
                ("Reset", "Reset this item", self.reset_current)):
            action = bar.addAction(icon)
            set_icon(action, {"Edit": "edit", "Delete": "remove", "Changes": "changes",
                              "Reset": "reset", "Map": "map"}.get(icon, icon.lower()))
            action.setToolTip(tip)
            action.triggered.connect(lambda _, h=handler: h())

    def not_done(self, title):
        QMessageBox.information(self, title, "Not done yet")

    def refresh_cards(self):
        """Show one card per element of the project."""
        self.cards.clear()
        for element in self.project.elements:
            item = QListWidgetItem()
            item.setSizeHint(CARD_SIZE)
            self.cards.addItem(item)
            self.cards.setItemWidget(item, make_card(element))

    def new_object(self):
        """Open the "New object" tab, or show it if it is already open."""
        for index in range(1, self.tabs.count()):
            if self.tabs.widget(index).property("new"):
                self.tabs.setCurrentIndex(index)
                return
        page = NewObjectPage(self.object_chosen)
        page.setProperty("new", True)
        self.tabs.setCurrentIndex(self.tabs.addTab(page, "New object"))

    def object_chosen(self, definition, name):
        """Replace the "New object" tab with the editor of the chosen actor."""
        page = self.tabs.currentWidget()
        self.tabs.removeTab(self.tabs.currentIndex())
        page.deleteLater()
        element = self.project.find(definition["type"], name)
        if element is None:
            element = Element(definition["type"], name)
            self.project.elements.append(element)
            self.on_change()
        self.open_element(self.cards.item(self.project.elements.index(element)))

    def open_element(self, item):
        """Open the tab of a card, or show it if it is already open."""
        element = self.project.elements[self.cards.row(item)]
        for index in range(1, self.tabs.count()):
            if self.tabs.widget(index).property("actor") == element.actor:
                self.tabs.setCurrentIndex(index)
                return
        page = build_editor(element, self.on_change)
        page.setProperty("actor", element.actor)
        index = self.tabs.addTab(page, actor_label(element.actor).split(" (")[0])
        self.tabs.setCurrentIndex(index)

    def open_map(self):
        """Open the map tab, or show it if it is already open."""
        for index in range(1, self.tabs.count()):
            if self.tabs.widget(index).property("map"):
                self.tabs.setCurrentIndex(index)
                return
        view = MapTab(self.edit_from_map)
        view.setProperty("map", True)
        self.tabs.setCurrentIndex(self.tabs.addTab(view, "Map"))


    def edit_from_map(self, name):
        """Open the actor chosen on the map, adding it to the project if needed."""
        kind = type_of(name)
        element = self.project.find(kind, name)
        if element is None:
            element = Element(kind, name)
            self.project.elements.append(element)
            self.on_change()
        self.open_element(self.cards.item(self.project.elements.index(element)))

    def edit_selected(self):
        item = self.cards.currentItem()
        if item:
            self.open_element(item)
    

    def remove_selected(self):
        """Remove the selected element from the project, after a confirmation."""
        row = self.cards.currentRow()
        if row < 0:
            return
        element = self.project.elements[row]
        name = actor_label(element.actor)
        answer = QMessageBox.question(self, "Remove", f"Remove {name} from the project?")
        if answer != QMessageBox.Yes:
            return
        for index in range(self.tabs.count() - 1, 0, -1):   # ferme son onglet
            if self.tabs.widget(index).property("actor") == element.actor:
                self.tabs.removeTab(index)
        self.project.elements.remove(element)
        self.on_change()        

    def reset_current(self):
        """Cancel every change of the open tab, or else of the selected card."""
        if QApplication.focusWidget():
            QApplication.focusWidget().clearFocus()    # valide la saisie en cours
        actor = self.tabs.currentWidget().property("actor")
        row = self.cards.currentRow()
        element = next((e for e in self.project.elements if e.actor == actor), None)
        if element is None and self.tabs.currentIndex() == 0 and row >= 0:
            element = self.project.elements[row]
        if element is None or not element.changes:
            return
        answer = QMessageBox.question(
            self, "Reset", f"Cancel all changes of {actor_label(element.actor)}?")
        if answer != QMessageBox.Yes:
            return
        element.changes.clear()
        self.on_change()
        for index in range(1, self.tabs.count()):      # reconstruit son onglet
            if self.tabs.widget(index).property("actor") == element.actor:
                title = self.tabs.tabText(index)
                page = build_editor(element, self.on_change)
                page.setProperty("actor", element.actor)
                self.tabs.removeTab(index)
                self.tabs.insertTab(index, page, title)
                self.tabs.setCurrentIndex(index)
                break

    def on_change(self):
        """Called after every change of the project."""
        self.refresh_cards()
        self.set_dirty(True)

    def set_dirty(self, dirty):
        self.dirty = dirty
        self.setWindowTitle(f"BOTW Mod Creator {VERSION} | {self.project.name}" + (" *" if dirty else ""))

    def save_project(self):
        """Ctrl+S: save the project."""
        if QApplication.focusWidget():
            QApplication.focusWidget().clearFocus()    # valide la saisie en cours
        self.project.save()
        self.set_dirty(False)

    def generate_mod(self):
        """Ask for the mod name, save the project and write the mod."""
        if QApplication.focusWidget():
            QApplication.focusWidget().clearFocus()    # valide la saisie en cours
        name, ok = QInputDialog.getText(self, "Generate mod", "Mod name:",
                                        text=self.project.name)
        if not ok or not name.strip():
            return
        self.project.name = name.strip()
        self.save_project()
        report = generate(self.project)
        if report.ok:
            QMessageBox.information(self, "Done", f"Mod written in:\n{report.mod_dir}")
        else:
            errors = "\n".join(f"{actor}: {msg}" for actor, msg in report.errors)
            QMessageBox.warning(self, "Done with errors", errors)

    def closeEvent(self, event):
        if QApplication.focusWidget():
            QApplication.focusWidget().clearFocus()
        if self.dirty:
            answer = QMessageBox.question(self, "Unsaved changes", "Quit without saving?")
            event.setAccepted(answer == QMessageBox.Yes)