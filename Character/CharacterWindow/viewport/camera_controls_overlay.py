# viewport/camera_controls_overlay.py
# Camera view control overlay in bottom-left of viewport

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton
from PyQt5.QtCore import Qt, pyqtSignal

from .mini_viewport_3d import MiniViewport3D


class CameraControlsOverlay(QWidget):
    """
    Camera controls overlay widget in bottom-left of viewport.

    Layout:
    - Top: Front/Left/Right/Top buttons
    - Bottom: 4 mini SimpleGridWidget viewports (actual 3D viewports!)
    """

    camera_view_changed = pyqtSignal(str)  # Emits view name

    def __init__(self, parent=None, objects_ref=None, state_manager=None, main_grid=None):
        super().__init__(parent)
        self.objects_ref = objects_ref or []
        self.state_manager = state_manager
        self.main_grid = main_grid  # Reference to main SimpleGridWidget

        # Semi-transparent background
        self.setAutoFillBackground(True)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            CameraControlsOverlay {
                background-color: rgba(30, 30, 30, 200);
                border: 1px solid #404040;
                border-radius: 6px;
            }
        """)

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)
        self.setLayout(main_layout)

        # View buttons row
        button_row = QHBoxLayout()
        button_row.setSpacing(4)

        view_names = ["Front", "Left", "Right", "Top"]
        for view_name in view_names:
            btn = QPushButton(view_name)
            btn.setFixedSize(60, 24)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #404040;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #5a9fd4;
                }
                QPushButton:pressed {
                    background-color: #4a8fc4;
                }
            """)
            btn.clicked.connect(lambda checked, v=view_name.lower(): self._on_view_button_clicked(v))
            button_row.addWidget(btn)

        main_layout.addLayout(button_row)

        # Mini viewport displays row - these are ACTUAL SimpleGridWidget instances!
        mini_viewport_row = QHBoxLayout()
        mini_viewport_row.setSpacing(4)

        # Create mini viewport widgets (real 3D viewports)
        self.mini_viewports = {}
        for view_name in ["front", "left", "right", "top"]:
            mini_vp = MiniViewport3D(
                view_name,
                state_manager=self.state_manager,
                main_grid=self.main_grid  # Pass main grid reference for object sharing
            )
            mini_vp.clicked.connect(self._on_mini_viewport_clicked)

            self.mini_viewports[view_name] = mini_vp
            mini_viewport_row.addWidget(mini_vp)

        main_layout.addLayout(mini_viewport_row)

        # Fixed size to fit content
        self.setFixedSize(260, 110)

    def _on_view_button_clicked(self, view_name: str):
        """Handle view button click - switch main viewport to this angle."""
        print(f"[CameraControls] View button clicked: {view_name}")
        self.camera_view_changed.emit(view_name)

    def _on_mini_viewport_clicked(self, view_name: str):
        """Handle mini viewport click - switch main viewport to this angle."""
        print(f"[CameraControls] Mini viewport clicked: {view_name}")
        self.camera_view_changed.emit(view_name)

    def update_objects(self, objects):
        """Update the objects reference for all mini viewports."""
        self.objects_ref = objects
        for mini_vp in self.mini_viewports.values():
            mini_vp.set_objects(objects)
