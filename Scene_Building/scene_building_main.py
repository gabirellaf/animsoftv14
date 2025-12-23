# Scene_Building/scene_building_main.py

from PyQt5.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt

class SceneBuildingWindow(QMainWindow):
    """Placeholder window for the Scene Building system."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Scene Building System")
        self.resize(800, 600)

        central_widget = QWidget()
        layout = QVBoxLayout()

        label = QLabel("Scene Building System Window (Placeholder)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 16px; padding: 20px;")

        layout.addWidget(label)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        self.show()
