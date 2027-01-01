# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The look of one card of the workspace: thumbnail, name and details."""

from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from botwlibs.actor import Actor
from botwlibs.bfres import Model
from botwlibs.names import actor_label
from ui_qt.model_view import ModelView

CARD_SIZE = QSize(380, 120)
THUMB = 96
ICONS = Path(__file__).parent / "icons"

_thumbnails = {}   # acteur -> image, dessinée une seule fois


def thumbnail(element):
    """Picture of the 3D model, or else the icon of the type."""
    if element.actor not in _thumbnails:
        try:
            folder, unit = Actor(element.type, element.actor).models()[0]
            picture = ModelView(*Model(folder, unit).merged()).pixmap()
        except Exception:
            picture = QPixmap(str(ICONS / f"{element.type}.png"))
        if not picture.isNull():
            picture = picture.scaled(THUMB, THUMB, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        _thumbnails[element.actor] = picture
    return _thumbnails[element.actor]


def text_label(text, style):
    label = QLabel(text)
    label.setStyleSheet(f"background: transparent; {style}")
    return label


def make_card(element):
    """Return the widget shown inside a card."""
    card = QWidget()
    card.setStyleSheet("background: transparent;")
    card.setAttribute(Qt.WA_TransparentForMouseEvents)   # les clics vont à la liste

    image = QLabel()
    image.setFixedSize(THUMB, THUMB)
    image.setAlignment(Qt.AlignCenter)
    image.setStyleSheet("background: #141b2d; border-radius: 6px; font-size: 28pt;")
    name = actor_label(element.actor).split(" (")[0]
    picture = thumbnail(element)
    if picture.isNull():
        image.setText(name[:1])          # ni modèle ni icône : l'initiale
    else:
        image.setPixmap(picture)

    count = len(element.changes)
    word = "change" if count == 1 else "changes"
    texts = QVBoxLayout()
    texts.setSpacing(2)
    texts.addStretch()
    texts.addWidget(text_label(name, "font-size: 16pt;"))
    texts.addWidget(text_label(f"{element.type.title()} · {count} {word}",
                               "color: #3fd0c9;"))
    texts.addWidget(text_label(element.actor, "color: #8b97b5; font-size: 9pt;"))
    texts.addWidget(text_label("Modified existing object", "color: #f0a44b; font-size: 9pt;"))
    texts.addStretch()

    row = QHBoxLayout(card)
    row.setContentsMargins(12, 10, 12, 10)
    row.setSpacing(14)
    row.addWidget(image)
    row.addLayout(texts, 1)
    return card
