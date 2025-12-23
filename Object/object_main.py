# Object/object_main.py

from PyQt5.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt

class ObjectWindow(QMainWindow):
    """Placeholder window for the Object system."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Object System")
        self.resize(800, 600)

        central_widget = QWidget()
        layout = QVBoxLayout()

        label = QLabel("Object System Window (Placeholder)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 16px; padding: 20px;")

        layout.addWidget(label)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        self.show()
