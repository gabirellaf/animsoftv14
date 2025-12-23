# utils/silhouette_thumbnail_generator.py
# Generates 2D front-view silhouette thumbnails for presets and parts

import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QSurfaceFormat, QImage, QPainter, QColor
from OpenGL.GL import *
import numpy as np
import json


class SilhouetteThumbnailRenderer(QOpenGLWidget):
    """
    Renders a 2D front-view silhouette of a mesh.
    Creates a transparent PNG with the shape filled in its saved color.
    """

    def __init__(self, mesh_data_list, width=400, height=600):
        """
        Args:
            mesh_data_list: List of dicts with keys: vertices, indices, position, rotation, scale, color
            width: Thumbnail width in pixels
            height: Thumbnail height in pixels
        """
        super().__init__()
        self.mesh_data_list = mesh_data_list
        self.thumbnail_saved = False
        self.output_path = None

        # Vertical orientation for preset previews
        self.setFixedSize(width, height)

        # Front view camera (orthographic)
        self.camera_distance = 8.0

    def initializeGL(self):
        """Set up OpenGL for silhouette rendering."""
        # Transparent background
        glClearColor(0.0, 0.0, 0.0, 0.0)
        glEnable(GL_DEPTH_TEST)

        # No lighting for flat silhouette
        glDisable(GL_LIGHTING)

        # Enable blending for transparency
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def resizeGL(self, w, h):
        """Handle window resize with orthographic projection."""
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()

        # Orthographic projection for true front view (no perspective)
        aspect = w / max(h, 1)
        size = 2.0  # View size
        glOrtho(-size * aspect, size * aspect, -size, size, 0.1, 100.0)

        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        """Render all meshes as flat silhouettes from front view."""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        # Position camera directly in front (looking along +Z axis)
        glTranslatef(0, 0, -self.camera_distance)

        # Render all meshes
        for mesh_data in self.mesh_data_list:
            glPushMatrix()

            # Apply transformations
            pos = mesh_data.get("position", [0, 0, 0])
            rot = mesh_data.get("rotation", [0, 0, 0])
            scale = mesh_data.get("scale", [1, 1, 1])

            glTranslatef(pos[0], pos[1], pos[2])
            glRotatef(rot[0], 1, 0, 0)
            glRotatef(rot[1], 0, 1, 0)
            glRotatef(rot[2], 0, 0, 1)
            glScalef(scale[0], scale[1], scale[2])

            # Set color (default gray if not specified)
            color = mesh_data.get("color", [0.7, 0.7, 0.7, 1.0])
            glColor4f(*color)

            # Render mesh as filled triangles
            vertices = np.array(mesh_data.get("vertices", []), dtype=np.float32)
            indices = np.array(mesh_data.get("indices", []), dtype=np.int32)

            if len(vertices) > 0 and len(indices) > 0:
                verts = vertices.reshape(-1, 3)

                glBegin(GL_TRIANGLES)
                for i in range(0, len(indices), 3):
                    i0, i1, i2 = indices[i], indices[i+1], indices[i+2]
                    if i0 < len(verts) and i1 < len(verts) and i2 < len(verts):
                        glVertex3fv(verts[i0])
                        glVertex3fv(verts[i1])
                        glVertex3fv(verts[i2])
                glEnd()

            glPopMatrix()

    def save_thumbnail(self, output_path):
        """Capture the current frame and save as transparent PNG."""
        self.output_path = output_path
        # Trigger one render
        self.update()
        # Schedule screenshot after render completes
        QTimer.singleShot(100, self._capture_screenshot)

    def _capture_screenshot(self):
        """Capture the rendered frame as a transparent PNG image."""
        try:
            # Grab the framebuffer (already a QPixmap)
            pixmap = self.grabFramebuffer()

            # Save as PNG (preserves transparency)
            pixmap.save(str(self.output_path), "PNG")
            print(f"[SilhouetteThumbnail] Saved 2D silhouette: {self.output_path}")
            self.thumbnail_saved = True
        except Exception as e:
            print(f"[SilhouetteThumbnail] Error saving thumbnail: {e}")
            import traceback
            traceback.print_exc()
            self.thumbnail_saved = True  # Mark as done even on error


def generate_silhouette_thumbnail(mesh_data_list, output_path, width=400, height=600):
    """
    Generate a 2D front-view silhouette thumbnail.

    Args:
        mesh_data_list: List of mesh data dicts (for multi-part presets)
        output_path: Path to save the PNG file
        width: Thumbnail width (default 400px for vertical rectangles)
        height: Thumbnail height (default 600px for vertical rectangles)

    Returns:
        Path to saved thumbnail
    """
    # Create QApplication if needed
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    # Set OpenGL format
    fmt = QSurfaceFormat()
    fmt.setVersion(2, 1)
    fmt.setDepthBufferSize(24)
    fmt.setAlphaBufferSize(8)  # Enable alpha channel for transparency
    QSurfaceFormat.setDefaultFormat(fmt)

    # Create renderer
    renderer = SilhouetteThumbnailRenderer(mesh_data_list, width, height)
    renderer.show()

    # Save thumbnail
    renderer.save_thumbnail(output_path)

    # Wait for save to complete
    while not renderer.thumbnail_saved:
        app.processEvents()

    renderer.close()

    return output_path


# Test when run directly
if __name__ == "__main__":
    # Test with a simple cube
    cube_mesh = {
        "vertices": [
            -0.5, -0.5, 0.5,  0.5, -0.5, 0.5,  0.5, 0.5, 0.5,  -0.5, 0.5, 0.5,  # Front
            -0.5, -0.5, -0.5,  0.5, -0.5, -0.5,  0.5, 0.5, -0.5,  -0.5, 0.5, -0.5,  # Back
        ],
        "indices": [
            0, 1, 2, 0, 2, 3,  # Front
            5, 4, 7, 5, 7, 6,  # Back
            4, 0, 3, 4, 3, 7,  # Left
            1, 5, 6, 1, 6, 2,  # Right
            3, 2, 6, 3, 6, 7,  # Top
            4, 5, 1, 4, 1, 0,  # Bottom
        ],
        "position": [0, 0, 0],
        "rotation": [0, 0, 0],
        "scale": [1, 1, 1],
        "color": [0.7, 0.7, 0.7, 1.0]
    }

    output = Path("test_silhouette.png")
    generate_silhouette_thumbnail([cube_mesh], output)
    print(f"Generated test silhouette: {output}")
