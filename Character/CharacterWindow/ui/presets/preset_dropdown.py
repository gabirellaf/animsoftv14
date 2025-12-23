# ui/presets/preset_dropdown.py
# Modular category dropdown component - extracted for reusability

from PyQt5.QtWidgets import QWidget, QHBoxLayout, QComboBox
from PyQt5.QtCore import pyqtSignal


class PresetCategoryDropdown(QWidget):
    """
    Reusable category dropdown for preset selection.
    Emits a signal when category changes with both display name and identifier.
    """

    # Emits (display_name, identifier) when category changes
    category_changed = pyqtSignal(str, str)

    # Category mapping: display name → internal identifier
    CATEGORIES = [
        ("Biped", "bipedal"),
        ("Quadruped", "quadrupedal"),
        ("Aerial", "aerial"),
        ("Aquatic", "aquatic"),
        ("Serpentine", "serpentine"),
        ("Mechanical", "mechanical"),
        ("Simple", "simple"),
        ("Custom (+)", "custom")
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        # Main layout
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self.setLayout(layout)

        # Category dropdown
        self.dropdown = QComboBox()
        self.dropdown.addItems([display for display, _ in self.CATEGORIES])

        # Clean dropdown styling without white borders
        self.dropdown.setStyleSheet("""
            QComboBox {
                background-color: #353535;
                color: white;
                border: 1px solid #4a4a4a;
                border-radius: 4px;
                padding: 6px 10px;
                font-size: 13px;
                min-width: 150px;
            }
            QComboBox:hover {
                background-color: #404040;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
                subcontrol-position: center right;
            }
            QComboBox::down-arrow {
                width: 0;
                height: 0;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #aaaaaa;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                background-color: #353535;
                color: white;
                selection-background-color: #5a9fd4;
                border: 1px solid #4a4a4a;
                outline: none;
                padding: 4px;
            }
            QComboBox QAbstractItemView::item {
                padding: 6px 10px;
                border: none;
                background-color: transparent;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #454545;
                color: white;
            }
            QComboBox QAbstractItemView::item:selected {
                background-color: #5a9fd4;
                color: white;
            }
        """)

        self.dropdown.currentIndexChanged.connect(self._on_category_changed)
        layout.addWidget(self.dropdown)
        layout.addStretch()

    def _on_category_changed(self, index):
        """Handle dropdown selection change."""
        if 0 <= index < len(self.CATEGORIES):
            display_name, identifier = self.CATEGORIES[index]
            self.category_changed.emit(display_name, identifier)

    def get_current_category(self):
        """Returns tuple of (display_name, identifier) for current selection."""
        index = self.dropdown.currentIndex()
        if 0 <= index < len(self.CATEGORIES):
            return self.CATEGORIES[index]
        return None

    def set_category_by_identifier(self, identifier: str):
        """Set dropdown to a specific category by identifier."""
        for i, (_, cat_id) in enumerate(self.CATEGORIES):
            if cat_id == identifier:
                self.dropdown.setCurrentIndex(i)
                return True
        return False

    def set_category_by_display_name(self, display_name: str):
        """Set dropdown to a specific category by display name."""
        for i, (display, _) in enumerate(self.CATEGORIES):
            if display == display_name:
                self.dropdown.setCurrentIndex(i)
                return True
        return False
