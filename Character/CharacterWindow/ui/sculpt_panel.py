# CharacterWindow/ui/sculpt_panel.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt


class SculptPanel(QWidget):
    """
    Placeholder for future sculpting tools.
    Will contain brush options, intensity sliders, etc.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        label = QLabel("[ Sculpt tools will appear here ]")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("""
            QLabel {
                color: #888888;
                font-size: 13px;
                padding: 40px;
            }
        """)

        layout.addWidget(label)
        layout.addStretch()

        self.setLayout(layout)
        self.setStyleSheet("background-color: #2A2A2A;")
