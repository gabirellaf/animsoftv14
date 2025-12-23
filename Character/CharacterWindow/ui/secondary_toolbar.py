# CharacterWindow/ui/secondary_toolbar.py

from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import Qt, pyqtSignal


class SecondaryToolbar(QWidget):
    """
    Secondary toolbar that sits below the main toolbar.
    Contains coordinate display toggle and camera view controls.
    """

    coordinate_toggle_changed = pyqtSignal(bool)  # True = show, False = hide
    camera_view_changed = pyqtSignal(str)  # Emits "front", "left", "right", "top"

    def __init__(self, event_bus=None, state_manager=None):
        super().__init__()

        self.event_bus = event_bus
        self.state_manager = state_manager

        self.setFixedHeight(36)
        self.setStyleSheet("""
            QWidget {
                background-color: #000000;
                border-bottom: 1px solid #1a1a1a;
            }
            QPushButton {
                background-color: #2a2a2a;
                border: none;
                color: #888888;
                padding: 6px 12px;
                font-size: 12px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3a3a3a;
                color: #aaaaaa;
            }
            QPushButton:checked {
                background-color: #5a9fd4;
                color: white;
            }
        """)

        layout = QHBoxLayout()
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(8)
        self.setLayout(layout)

        # Coordinate display toggle button
        self.coord_toggle_btn = QPushButton("Show Coordinates")
        self.coord_toggle_btn.setCheckable(True)
        self.coord_toggle_btn.setChecked(False)  # Start hidden
        self.coord_toggle_btn.clicked.connect(self._on_coord_toggle)
        layout.addWidget(self.coord_toggle_btn)

        # Camera view controls moved to viewport overlay (bottom-left)

        layout.addStretch()

    def _on_coord_toggle(self):
        """Handle coordinate toggle button click."""
        is_checked = self.coord_toggle_btn.isChecked()
        self.coord_toggle_btn.setText("Hide Coordinates" if is_checked else "Show Coordinates")
        self.coordinate_toggle_changed.emit(is_checked)

    def _on_camera_view(self, view_name):
        """Handle camera view button click."""
        print(f"[SecondaryToolbar] Camera view changed to: {view_name}")
        self.camera_view_changed.emit(view_name)
