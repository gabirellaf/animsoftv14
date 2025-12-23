#!/usr/bin/env python3
"""
Regenerate just the heart icon with the improved mesh.
"""

import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QImage
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from objects.primitives.heart_primitive import create_heart


class FocusedRenderWidget(QOpenGLWidget):
    """Ultra-focused OpenGL widget - transparent background, shape fills frame."""

    def __init__(self):
        super().__init__()
        self.current_mesh = None
        self.camera_distance = 2.1
        self.camera_pitch = 20.0
        self.camera_yaw = -35.0

    def initializeGL(self):
        """Initialize OpenGL settings."""
        glClearColor(0.0, 0.0, 0.0, 0.0)
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LESS)
        glShadeModel(GL_SMOOTH)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        light_pos = [2.0, 3.0, 2.0, 1.0]
        light_ambient = [0.4, 0.4, 0.4, 1.0]
        light_diffuse = [1.0, 1.0, 1.0, 1.0]

        glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
        glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def resizeGL(self, w, h):
        """Handle window resize."""
        if h == 0:
            h = 1
        glViewport(0, 0, w, h)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(42.0, w / h, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        """Render the scene."""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        camera_x = self.camera_distance * np.cos(np.radians(self.camera_pitch)) * np.sin(np.radians(self.camera_yaw))
        camera_y = self.camera_distance * np.sin(np.radians(self.camera_pitch))
        camera_z = self.camera_distance * np.cos(np.radians(self.camera_pitch)) * np.cos(np.radians(self.camera_yaw))

        gluLookAt(camera_x, camera_y, camera_z, 0, 0, 0, 0, 1, 0)

        if self.current_mesh is not None:
            self._draw_mesh(self.current_mesh)

    def _draw_mesh(self, mesh):
        """Draw a mesh using its vertices and faces."""
        vertices = mesh["vertices"]
        faces = mesh["faces"]

        glColor3f(0.9, 0.9, 0.95)

        glBegin(GL_TRIANGLES)
        for face in faces:
            v0 = vertices[face[0]]
            v1 = vertices[face[1]]
            v2 = vertices[face[2]]

            edge1 = v1 - v0
            edge2 = v2 - v0
            normal = np.cross(edge1, edge2)
            normal = normal / (np.linalg.norm(normal) + 1e-8)

            glNormal3f(normal[0], normal[1], normal[2])

            for vertex_idx in face:
                vertex = vertices[vertex_idx]
                glVertex3f(vertex[0], vertex[1], vertex[2])
        glEnd()

    def set_mesh(self, mesh):
        """Set the mesh to render."""
        self.current_mesh = mesh
        self.update()


def regenerate_heart():
    """Regenerate the heart icon."""
    app = QApplication(sys.argv)

    widget = FocusedRenderWidget()
    widget.resize(512, 512)
    widget.show()

    print("Regenerating heart icon...")

    # Create heart mesh
    heart_obj = create_heart()
    vertices = heart_obj.vertices.reshape(-1, 3)
    indices = heart_obj.indices.reshape(-1, 3)

    mesh = {
        "vertices": vertices,
        "faces": indices
    }

    # Load mesh
    widget.set_mesh(mesh)
    widget.update()
    widget.repaint()

    def capture():
        image = widget.grabFramebuffer()

        # Save to both locations
        ui_path = Path("ui/icons/primitives/heart.png")
        primitive_path = Path("primitive_images/heart_icon.png")

        success1 = image.save(str(ui_path), "PNG", 95)
        success2 = image.save(str(primitive_path), "PNG", 95)

        if success1 and success2:
            print("✓ Heart icon regenerated successfully!")
        else:
            print("✗ Failed to save heart icon")

        app.quit()

    QTimer.singleShot(300, capture)
    return app.exec_()


if __name__ == "__main__":
    sys.exit(regenerate_heart())
