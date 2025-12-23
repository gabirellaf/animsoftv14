# ui/presets/preset_previews/custom_preview_grid.py
# Custom category preview grid with "Create New Preset" button

from pathlib import Path
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PyQt5.QtCore import pyqtSignal

from ui.presets.preset_previews.preset_preview_grid import PresetPreviewGrid


class CustomPreviewGrid(QWidget):
    """
    Special preview grid for Custom category.
    Shows all custom preset previews + "Create New Preset" button at bottom.
    """

    # Signals
    preview_clicked = pyqtSignal(str, str)  # (category_name, preset_name)
    create_new_clicked = pyqtSignal()  # User wants to create a new preset
    rename_requested = pyqtSignal(str, str)  # (category_name, preset_name)
    resize_requested = pyqtSignal(str, str)  # (category_name, preset_name)

    def __init__(self, category_name: str, category_folder: Path, parent=None):
        super().__init__(parent)

        self.category_name = category_name
        self.category_folder = category_folder

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(8)
        self.setLayout(main_layout)

        # ===============================================================
        # PREVIEW GRID (shows existing custom presets)
        # ===============================================================
        self.preview_grid = PresetPreviewGrid(
            category_name=category_name,
            category_folder=category_folder
        )

        # Forward preview clicks
        self.preview_grid.preview_clicked.connect(
            lambda cat, name: self.preview_clicked.emit(cat, name)
        )
        # Forward rename/resize requests
        self.preview_grid.rename_requested.connect(
            lambda cat, name: self.rename_requested.emit(cat, name)
        )
        self.preview_grid.resize_requested.connect(
            lambda cat, name: self.resize_requested.emit(cat, name)
        )

        main_layout.addWidget(self.preview_grid, stretch=1)

        # ===============================================================
        # "CREATE NEW PRESET" BUTTON (bottom)
        # ===============================================================
        create_btn = QPushButton("+ Create New Preset")
        create_btn.setFixedHeight(44)
        create_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a9fd4;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                margin: 8px;
            }
            QPushButton:hover {
                background-color: #6aafea;
            }
            QPushButton:pressed {
                background-color: #4a8fc4;
            }
        """)
        create_btn.clicked.connect(self.create_new_clicked.emit)

        main_layout.addWidget(create_btn)
