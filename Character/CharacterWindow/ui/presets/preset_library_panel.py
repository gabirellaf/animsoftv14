# preset_library_panel.py
# Displays preset categories and the preset cards inside them.

import os
from pathlib import Path

from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton,
    QScrollArea, QGridLayout, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QColor, QPainter


# ================================================================
# PRESET CARD WIDGET (thumbnail + name)
# ================================================================

class PresetCardWidget(QWidget):
    """
    A clickable card that represents a saved preset.
    Shows:
        - thumbnail (placeholder if missing)
        - preset name

    Emits:
        clicked(str): the preset name
    """

    clicked = pyqtSignal(str)

    def __init__(self, preset_name: str, preset_folder: str):
        super().__init__()

        self.preset_name = preset_name
        self.preset_folder = preset_folder

        self.setFixedSize(180, 200)
        self.setStyleSheet("""
            QWidget {
                background-color: #2f2f2f;
                border-radius: 8px;
            }
            QWidget:hover {
                background-color: #383838;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)
        self.setLayout(layout)

        # Thumbnail
        thumbnail_path = Path(preset_folder) / f"{preset_name}.png"

        if thumbnail_path.exists():
            pix = QPixmap(str(thumbnail_path))
        else:
            # Placeholder thumbnail
            pix = QPixmap(128, 128)
            pix.fill(QColor(90, 90, 90))
            painter = QPainter(pix)
            painter.setPen(QColor(150, 150, 150))
            painter.drawRect(4, 4, 120, 120)
            painter.drawText(20, 70, "No Preview")
            painter.end()

        thumb_label = QLabel()
        thumb_label.setPixmap(pix.scaled(140, 140, Qt.KeepAspectRatio))
        thumb_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(thumb_label)

        # Preset Name
        name_label = QLabel(preset_name)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setStyleSheet("font-size: 14px; color: white;")
        layout.addWidget(name_label)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.preset_name)


# ================================================================
# PRESET CATEGORY PANEL
# (shows all preset cards for one category)
# ================================================================

class PresetCategoryPanel(QWidget):
    """
    Displays a scrollable grid of preset cards for a category.
    """

    preset_selected = pyqtSignal(str)

    def __init__(self, category_name: str, presets_path="presets"):
        super().__init__()

        self.category = category_name
        self.presets_path = Path(presets_path)

        layout = QVBoxLayout()
        layout.setContentsMargins(4, 4, 4, 4)
        self.setLayout(layout)

        title = QLabel(category_name)
        title.setStyleSheet("font-size: 18px; color: white;")
        layout.addWidget(title)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        container = QWidget()
        grid = QGridLayout()
        grid.setSpacing(12)
        grid.setContentsMargins(6, 6, 6, 6)
        container.setLayout(grid)

        scroll.setWidget(container)
        layout.addWidget(scroll)

        # Load presets for this category
        category_folder = self.presets_path / category_name
        if category_folder.exists():
            preset_folders = sorted([
                f for f in os.listdir(category_folder)
                if (category_folder / f).is_dir()
            ])
        else:
            preset_folders = []

        # Add cards
        row = 0
        col = 0
        for preset_name in preset_folders:
            card = PresetCardWidget(
                preset_name=preset_name,
                preset_folder=str(category_folder / preset_name)
            )
            card.clicked.connect(self.preset_selected.emit)
            grid.addWidget(card, row, col)

            col += 1
            if col >= 3:
                col = 0
                row += 1


# ================================================================
# PRESET LIBRARY PANEL
# (manages category switching + shows category panels)
# ================================================================

class PresetLibraryPanel(QWidget):
    """
    Lives inside the right-side Presets tab.
    Shows categories:
        - bipedal
        - quadrupedal
        - aquatic
        - aerial
        - serpentine
        - custom

    Clicking a category loads its preset cards.
    """

    preset_chosen = pyqtSignal(str)

    def __init__(self, presets_path="presets"):
        super().__init__()

        self.presets_path = Path(presets_path)

        main = QVBoxLayout()
        main.setContentsMargins(4, 4, 4, 4)
        self.setLayout(main)

        # Category bar
        cat_bar = QHBoxLayout()
        categories = ["bipedal", "quadrupedal", "aerial", "aquatic", "serpentine", "custom"]

        self.category_buttons = []
        for name in categories:
            btn = QPushButton(name.capitalize())
            btn.setFixedHeight(32)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #404040;
                    color: white;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    background-color: #505050;
                }
            """)
            btn.clicked.connect(lambda _, c=name: self.show_category(c))
            cat_bar.addWidget(btn)
            self.category_buttons.append(btn)

        main.addLayout(cat_bar)

        # Container for category panels
        self.category_container = QVBoxLayout()
        main.addLayout(self.category_container)

        # Load default (bipedal)
        self.current_panel = None
        self.show_category("bipedal")

    def show_category(self, category_name: str):
        """Clears container and loads a new category panel."""
        if self.current_panel:
            self.current_panel.setParent(None)

        panel = PresetCategoryPanel(category_name, presets_path=str(self.presets_path))
        panel.preset_selected.connect(self.preset_chosen.emit)
        self.category_container.addWidget(panel)
        self.current_panel = panel
