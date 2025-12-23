# Main_Window/UI/Panels/scene_script_panel.py

from PyQt5.QtWidgets import QDockWidget, QWidget, QVBoxLayout, QLabel

def create_scene_script_panel(parent):
    """Creates the scene and script panel (left side)."""
    dock = QDockWidget("Scenes & Script", parent)
    dock.setFeatures(QDockWidget.NoDockWidgetFeatures)

    container = QWidget()
    layout = QVBoxLayout()
    layout.addWidget(QLabel("Scene Preview (Placeholder)"))
    layout.addWidget(QLabel("Script Viewer (Read-only)"))

    container.setLayout(layout)
    dock.setWidget(container)
    return dock
