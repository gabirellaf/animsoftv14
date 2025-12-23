# utils/preset_3d_thumbnail_generator.py
# Generates 3D preset thumbnails by rendering the actual scene arrangement

import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QSurfaceFormat
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import json

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


class Preset3DThumbnailRenderer(QOpenGLWidget):
    """
    Renders a preset in 3D showing the actual arrangement of parts.
    This gives a much better preview than just stacking 2D icons.
    """

    def __init__(self, preset_data, preset_folder):
        super().__init__()
        self.preset_data = preset_data
        self.preset_folder = Path(preset_folder)
        self.meshes = []  # List of (vertices, indices, position, rotation, scale)
        self.thumbnail_saved = False
        self.output_path = None

        # Vertical orientation to match preset preview tiles
        # Taller than wide to show stacked parts better
        self.setFixedSize(400, 600)

        # Camera settings for good view of the preset
        self.camera_distance = 5.0
        self.camera_pitch = 25.0  # Looking down slightly
        self.camera_yaw = -35.0   # Angled view

    def initializeGL(self):
        """Set up OpenGL for rendering."""
        # Light gray background for better visibility
        glClearColor(0.85, 0.85, 0.85, 1.0)  # Light gray instead of transparent
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_LIGHT1)  # Add second light for better illumination
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # Main key light (bright, from top-front-right)
        glLightfv(GL_LIGHT0, GL_POSITION, [10.0, 15.0, 10.0, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.5, 0.5, 0.5, 1.0])  # Brighter ambient
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])  # Full white diffuse
        glLightfv(GL_LIGHT0, GL_SPECULAR, [0.8, 0.8, 0.8, 1.0])

        # Fill light (softer, from left side)
        glLightfv(GL_LIGHT1, GL_POSITION, [-10.0, 5.0, 5.0, 1.0])
        glLightfv(GL_LIGHT1, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
        glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.6, 0.6, 0.6, 1.0])

        # Brighter material properties for better visibility
        glMaterialfv(GL_FRONT, GL_AMBIENT, [0.4, 0.4, 0.4, 1.0])
        glMaterialfv(GL_FRONT, GL_DIFFUSE, [0.9, 0.9, 0.9, 1.0])  # Much brighter
        glMaterialfv(GL_FRONT, GL_SPECULAR, [0.7, 0.7, 0.7, 1.0])
        glMaterialf(GL_FRONT, GL_SHININESS, 64.0)

        # Load all meshes from the preset
        self._load_preset_meshes()

    def _load_preset_meshes(self):
        """Load all mesh data from the preset parts."""
        parts = self.preset_data.get("parts", [])

        for part in parts:
            mesh_file = part.get("mesh_file", "")
            if not mesh_file:
                continue

            mesh_path = self.preset_folder / mesh_file
            if not mesh_path.exists():
                print(f"[Preset3DThumb] Warning: Mesh file not found: {mesh_path}")
                continue

            try:
                # Load mesh data
                with open(mesh_path, "r") as f:
                    mesh_data = json.load(f)

                vertices = np.array(mesh_data.get("vertices", []), dtype=np.float32)
                indices = np.array(mesh_data.get("indices", []), dtype=np.int32)

                # Get transform data
                position = np.array(part.get("position", [0, 0, 0]), dtype=np.float32)
                rotation = np.array(part.get("rotation", [0, 0, 0]), dtype=np.float32)
                scale = np.array(part.get("scale", [1, 1, 1]), dtype=np.float32)

                # Compute normals if not present
                normals = mesh_data.get("normals", [])
                if not normals:
                    normals = self._compute_normals(vertices, indices)
                else:
                    normals = np.array(normals, dtype=np.float32)

                self.meshes.append({
                    "vertices": vertices,
                    "indices": indices,
                    "normals": normals,
                    "position": position,
                    "rotation": rotation,
                    "scale": scale
                })

                print(f"[Preset3DThumb] Loaded mesh: {mesh_file}")

            except Exception as e:
                print(f"[Preset3DThumb] Error loading mesh {mesh_file}: {e}")

        print(f"[Preset3DThumb] Loaded {len(self.meshes)} meshes total")

    def _compute_normals(self, vertices, indices):
        """Compute simple per-vertex normals."""
        # Reshape vertices
        verts = vertices.reshape(-1, 3)
        num_verts = len(verts)

        # Initialize normals
        normals = np.zeros((num_verts, 3), dtype=np.float32)

        # Compute face normals and accumulate
        for i in range(0, len(indices), 3):
            i0, i1, i2 = indices[i], indices[i+1], indices[i+2]
            v0, v1, v2 = verts[i0], verts[i1], verts[i2]

            # Compute face normal
            edge1 = v1 - v0
            edge2 = v2 - v0
            normal = np.cross(edge1, edge2)

            # Accumulate to vertices
            normals[i0] += normal
            normals[i1] += normal
            normals[i2] += normal

        # Normalize
        for i in range(num_verts):
            length = np.linalg.norm(normals[i])
            if length > 0:
                normals[i] /= length

        return normals.flatten()

    def resizeGL(self, w, h):
        """Handle window resize."""
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(42.0, w / max(h, 1), 0.01, 1000.0)
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        """Render the preset scene."""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        # Position camera
        pitch_rad = np.radians(self.camera_pitch)
        yaw_rad = np.radians(self.camera_yaw)

        cam_x = self.camera_distance * np.cos(pitch_rad) * np.sin(yaw_rad)
        cam_y = self.camera_distance * np.sin(pitch_rad)
        cam_z = self.camera_distance * np.cos(pitch_rad) * np.cos(yaw_rad)

        gluLookAt(
            cam_x, cam_y, cam_z,  # Eye position
            0, 0, 0,               # Look at origin
            0, 1, 0                # Up vector
        )

        # Render all meshes
        for mesh in self.meshes:
            glPushMatrix()

            # Apply transformations
            glTranslatef(*mesh["position"])
            glRotatef(mesh["rotation"][0], 1, 0, 0)
            glRotatef(mesh["rotation"][1], 0, 1, 0)
            glRotatef(mesh["rotation"][2], 0, 0, 1)
            glScalef(*mesh["scale"])

            # Render mesh
            self._render_mesh(
                mesh["vertices"],
                mesh["indices"],
                mesh["normals"]
            )

            glPopMatrix()

    def _render_mesh(self, vertices, indices, normals):
        """Render a single mesh using OpenGL."""
        verts = vertices.reshape(-1, 3)

        # Check if normals exist and match vertex count
        has_normals = len(normals) > 0
        if has_normals:
            norms = normals.reshape(-1, 3)
            # Verify normals array size
            has_normals = len(norms) == len(verts)

        glBegin(GL_TRIANGLES)
        for i in range(0, len(indices), 3):
            i0, i1, i2 = indices[i], indices[i+1], indices[i+2]

            # Only use normals if they exist and match
            if has_normals and i0 < len(norms) and i1 < len(norms) and i2 < len(norms):
                glNormal3fv(norms[i0])
                glVertex3fv(verts[i0])

                glNormal3fv(norms[i1])
                glVertex3fv(verts[i1])

                glNormal3fv(norms[i2])
                glVertex3fv(verts[i2])
            else:
                # Compute face normal on the fly
                v0, v1, v2 = verts[i0], verts[i1], verts[i2]
                edge1 = v1 - v0
                edge2 = v2 - v0
                normal = np.cross(edge1, edge2)
                norm_length = np.linalg.norm(normal)
                if norm_length > 0:
                    normal /= norm_length

                glNormal3fv(normal)
                glVertex3fv(v0)
                glVertex3fv(v1)
                glVertex3fv(v2)

        glEnd()

    def save_thumbnail(self, output_path):
        """Capture the current frame and save as PNG."""
        self.output_path = output_path
        # Trigger one render
        self.update()
        # Schedule screenshot after render completes
        QTimer.singleShot(100, self._capture_screenshot)

    def _capture_screenshot(self):
        """Capture the rendered frame as an image."""
        try:
            pixmap = self.grabFramebuffer()
            pixmap.save(str(self.output_path))
            print(f"[Preset3DThumb] Saved thumbnail: {self.output_path}")
            self.thumbnail_saved = True
        except Exception as e:
            print(f"[Preset3DThumb] Error saving thumbnail: {e}")
            self.thumbnail_saved = True  # Mark as done even on error


def generate_preset_3d_thumbnail(preset_folder, preset_data, output_path=None):
    """
    Generate a 3D thumbnail for a preset showing the actual arrangement.

    Args:
        preset_folder: Path to preset folder containing mesh files
        preset_data: Preset metadata dict with parts list
        output_path: Optional output path (defaults to preset_folder/<name>.png)

    Returns:
        Path to saved thumbnail
    """
    preset_name = preset_data.get("preset_name", "unknown")
    preset_folder = Path(preset_folder)

    if output_path is None:
        output_path = preset_folder / f"{preset_name}.png"

    # Create QApplication if needed
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    # Set OpenGL format
    fmt = QSurfaceFormat()
    fmt.setVersion(2, 1)
    fmt.setDepthBufferSize(24)
    QSurfaceFormat.setDefaultFormat(fmt)

    # Create renderer
    renderer = Preset3DThumbnailRenderer(preset_data, preset_folder)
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
    test_preset_folder = Path("presets/custom/cube.preset")
    test_preset_file = test_preset_folder / "cube.preset"

    if test_preset_file.exists():
        with open(test_preset_file, "r") as f:
            preset_data = json.load(f)

        output = generate_preset_3d_thumbnail(
            test_preset_folder,
            preset_data
        )
        print(f"Generated test thumbnail: {output}")
    else:
        print(f"Test preset not found: {test_preset_file}")
