# viewport/mini_viewport_3d.py
# Mini viewport - a locked-camera version of SimpleGridWidget

from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QPainter, QPen, QColor
from .simple_grid_widget import SimpleGridWidget


class MiniViewport3D(SimpleGridWidget):
    """
    Mini viewport that uses the ACTUAL SimpleGridWidget rendering.
    Just locks the camera to a specific angle and disables user input.

    This ensures you see EXACTLY what's in the main viewport, from a fixed angle.
    """

    clicked = pyqtSignal(str)  # Emits view name when clicked

    def __init__(self, view_name: str, state_manager=None, main_grid=None, parent=None):
        """
        Args:
            view_name: "front", "left", "right", or "top"
            state_manager: Reference to main state manager
            main_grid: Reference to the main SimpleGridWidget (to share objects list)
            parent: Parent widget
        """
        # Initialize as SimpleGridWidget (gets all rendering code!)
        super().__init__(state_manager=state_manager)

        self.view_name = view_name
        self.is_hovered = False
        self.locked_camera = True  # Flag to prevent camera changes
        self.main_grid = main_grid  # Keep reference to main grid

        # CRITICAL: Share the exact same objects list as the main grid
        if main_grid is not None:
            self.objects = main_grid.objects  # Direct reference, not a copy!

        # Set fixed size
        self.setFixedSize(60, 60)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(f"{view_name.capitalize()} View")

        # Camera angles for each view
        self.camera_angles = {
            "front": {"rot_x": 0, "rot_y": 0, "distance": 8.0},
            "left": {"rot_x": 0, "rot_y": 90, "distance": 8.0},
            "right": {"rot_x": 0, "rot_y": -90, "distance": 8.0},
            "top": {"rot_x": 89, "rot_y": 0, "distance": 8.0}
        }

        # Set the locked camera angle
        self._set_locked_camera()

        # Disable gizmo for mini viewports (keep selection_manager for rendering)
        self.gizmo_enabled = False

        # Update continuously
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update)
        self.update_timer.start(33)  # ~30 FPS for mini viewports

    def _set_locked_camera(self):
        """Set camera to the locked angle for this view."""
        angles = self.camera_angles.get(self.view_name, {"rot_x": 0, "rot_y": 0, "distance": 8.0})
        self.rot_x = angles["rot_x"]
        self.rot_y = angles["rot_y"]
        self.distance = angles["distance"]
        self.pan_x = 0.0
        self.pan_y = 0.0

    def mousePressEvent(self, event):
        """Override to emit click signal instead of handling normally."""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.view_name)
            event.accept()

    def mouseMoveEvent(self, event):
        """Disable mouse movement (camera is locked)."""
        event.accept()

    def mouseReleaseEvent(self, event):
        """Disable mouse release."""
        event.accept()

    def wheelEvent(self, event):
        """Disable zoom (camera is locked)."""
        event.accept()

    def keyPressEvent(self, event):
        """Disable keyboard input."""
        event.accept()

    def paintEvent(self, event):
        """Override paint event to add hover border."""
        # Call parent paintGL through making OpenGL current
        super().paintEvent(event)

        # Draw hover border on top
        if self.is_hovered:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)

            pen = QPen(QColor(90, 159, 212), 3)  # #5a9fd4
            painter.setPen(pen)

            rect = self.rect().adjusted(1, 1, -1, -1)
            painter.drawRoundedRect(rect, 3, 3)

    def enterEvent(self, event):
        """Handle mouse enter for hover effect."""
        self.is_hovered = True
        self.update()

    def leaveEvent(self, event):
        """Handle mouse leave."""
        self.is_hovered = False
        self.update()

    def set_objects(self, objects):
        """Update objects reference (shares with main viewport)."""
        # Not needed anymore - we directly reference main_grid.objects
        # Keeping this for backward compatibility but it doesn't do anything
        pass

    def cleanup(self):
        """Stop update timer."""
        if hasattr(self, 'update_timer') and self.update_timer:
            self.update_timer.stop()

    def __del__(self):
        """Cleanup on deletion."""
        try:
            self.cleanup()
        except:
            pass
