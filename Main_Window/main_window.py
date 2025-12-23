# Main_Window/main_window.py

import sys
import os

# Add parent directory to path to import from Main_Window and root-level modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QStatusBar, QDockWidget, QFrame, QVBoxLayout, QWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

# UI Components
from Main_Window.UI.Toolbars.main_toolbar import create_main_toolbar
from Main_Window.UI.Toolbars.system_toolbar import create_system_toolbar
from Main_Window.UI.Panels.scene_script_panel import create_scene_script_panel
from Main_Window.UI.Panels.camera_panel import create_camera_panel
from Main_Window.UI.Timelines.frame_timeline import create_frame_timeline
from Main_Window.UI.Timelines.secondary_timeline import create_secondary_timeline
from Main_Window.UI.Timelines.fps_display import create_fps_display

# Viewport
from Main_Window.ViewportEngine.viewport_widget import ViewportWidget

# Import system-wide colors
from colors import BG_COLOR, TEXT_COLOR, DOCK_BG, TOOLBAR_BG, BORDER_COLOR

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AnimSoft - Main Window")
        self.resize(1600, 900)
        self.object_counter = 1

        # Set professional font
        font = QFont("Helvetica", 10)
        QApplication.setFont(font)

        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {BG_COLOR};
                color: {TEXT_COLOR};
            }}
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 12px;
                font-family: Helvetica, Arial, sans-serif;
            }}
            QDockWidget {{
                background-color: {DOCK_BG};
                border: 1px solid {BORDER_COLOR};
                font-family: Helvetica, Arial, sans-serif;
            }}
            QDockWidget::title {{
                background-color: {TOOLBAR_BG};
                padding: 4px;
                font-weight: bold;
            }}
            QToolBar {{
                background-color: {TOOLBAR_BG};
                spacing: 6px;
                border: 1px solid {BORDER_COLOR};
            }}
            QToolButton {{
                font-family: Helvetica, Arial, sans-serif;
            }}
            QPushButton {{
                font-family: Helvetica, Arial, sans-serif;
            }}
        """)

        self.setup_ui()
        self.setStatusBar(QStatusBar(self))

    def setup_ui(self):
        """Sets up the main window UI components."""
        # Toolbars
        self.addToolBar(Qt.TopToolBarArea, create_main_toolbar(self, self.handle_add_object))
        self.addToolBarBreak()
        self.addToolBar(Qt.TopToolBarArea, create_system_toolbar(self))

        # Dock Panels
        self.addDockWidget(Qt.LeftDockWidgetArea, create_scene_script_panel(self))
        self.addDockWidget(Qt.RightDockWidgetArea, create_camera_panel(self))

        # Main Viewport (center)
        self.setCentralWidget(ViewportWidget())

        # Timeline Panel (bottom)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.create_timeline_dock())

    def create_timeline_dock(self):
        """Creates the timeline dock widget."""
        timeline_dock = QDockWidget("Timeline", self)
        timeline_dock.setFeatures(QDockWidget.NoDockWidgetFeatures)

        frame = QFrame()
        layout = QVBoxLayout()
        layout.addWidget(create_frame_timeline())
        layout.addWidget(create_secondary_timeline())
        layout.addWidget(create_fps_display())
        frame.setLayout(layout)

        timeline_dock.setWidget(frame)
        return timeline_dock

    def handle_add_object(self):
        """Handles the Add Object action."""
        print(f"Object {self.object_counter} added.")
        self.object_counter += 1


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
