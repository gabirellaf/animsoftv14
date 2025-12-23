# Main_Window/ViewportEngine/viewport_widget.py

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
from colors import PANEL_BG, TEXT_COLOR

class ViewportWidget(QWidget):
    """Main viewport widget for the center of the main window."""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Sets up the viewport UI."""
        layout = QVBoxLayout()

        label = QLabel("3D Viewport (Placeholder)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(f"""
            QLabel {{
                font-size: 18px;
                color: {TEXT_COLOR};
                background-color: {PANEL_BG};
            }}
        """)

        layout.addWidget(label)
        self.setLayout(layout)
        self.setStyleSheet(f"background-color: {PANEL_BG};")
