# Main_Window/UI/Panels/camera_panel.py

from PyQt5.QtWidgets import QDockWidget, QWidget, QVBoxLayout, QLabel

def create_camera_panel(parent):
    """Creates the camera preview panel (right side)."""
    dock = QDockWidget("Camera View", parent)
    dock.setFeatures(QDockWidget.NoDockWidgetFeatures)

    container = QWidget()
    layout = QVBoxLayout()
    layout.addWidget(QLabel("Camera Preview (Placeholder)"))

    container.setLayout(layout)
    dock.setWidget(container)
    return dock
