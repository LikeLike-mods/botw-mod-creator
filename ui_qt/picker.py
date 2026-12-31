"""A window to search an actor of one type and choose it."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout

from botwlibs.data.game_paths import UPDATE
from botwlibs.names import actor_label


def pick_actor(parent, definition):
    """Return the chosen actor name, or None if the window is closed."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(definition["label"])
    dialog.resize(450, 500)
    search = QLineEdit()
    search.setPlaceholderText("Search…")
    actors = QListWidget()

    prefixes = definition["prefix"]
    if isinstance(prefixes, str):
        prefixes = [prefixes]
    folder = UPDATE / "Actor" / "Pack"
    for prefix in prefixes:
        for path in sorted(folder.glob(f"{prefix}*.sbactorpack")):
            item = QListWidgetItem(actor_label(path.stem))
            item.setData(Qt.UserRole, path.stem)
            actors.addItem(item)

    def filter_list(text):
        for row in range(actors.count()):
            item = actors.item(row)
            item.setHidden(text.lower() not in item.text().lower())

    search.textChanged.connect(filter_list)
    actors.itemDoubleClicked.connect(lambda _: dialog.accept())

    column = QVBoxLayout(dialog)
    column.addWidget(search)
    column.addWidget(actors)

    if dialog.exec() == QDialog.Accepted:
        return actors.currentItem().data(Qt.UserRole)
    return None