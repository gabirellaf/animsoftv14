#!/usr/bin/env python3
"""
Generate focused thumbnails for primitive_images directory.
Creates tight, centered images with transparent background showing just the shape.
"""

import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QImage
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import all primitive creators from objects/primitives (same as clean_thumbnail_generator)
from objects.primitives.cube_primitive import create_cube
from objects.primitives.sphere_primitive import create_sphere
from objects.primitives.cylinder_primitive import create_cylinder
from objects.primitives.cone_primitive import create_cone
from objects.primitives.torus_primitive import create_torus
from objects.primitives.capsule_primitive import create_capsule
from objects.primitives.pyramid_primitive import create_pyramid
from objects.primitives.half_sphere_primitive import create_half_sphere
from objects.primitives.wedge_primitive import create_wedge
from objects.primitives.mesh_plane_primitive import create_mesh_plane
from objects.primitives.star_primitive import create_star
from objects.primitives.heart_primitive import create_heart
from objects.primitives.diamond_primitive import create_diamond
from objects.primitives.octahedron_primitive import create_octahedron
from objects.primitives.prism_primitive import create_prism
from objects.primitives.tube_primitive import create_tube
from objects.primitives.ring_primitive import create_ring
from objects.primitives.oval_primitive import create_oval
from objects.primitives.teardrop_primitive import create_teardrop
from objects.primitives.crescent_primitive import create_crescent
from objects.primitives.disc_primitive import create_disc
from objects.primitives.hexagon_primitive import create_hexagon
from objects.primitives.octagon_primitive import create_octagon
from objects.primitives.cross_primitive import create_cross
from objects.primitives.arrow_primitive import create_arrow
from objects.primitives.gear_primitive import create_gear


# Map shape names to their creator functions
SHAPE_CREATORS = {
    "cube": create_cube,
    "sphere": create_sphere,
    "cylinder": create_cylinder,
    "cone": create_cone,
    "torus": create_torus,
    "capsule": create_capsule,
    "pyramid": create_pyramid,
    "half_sphere": create_half_sphere,
    "wedge": create_wedge,
    "mesh_plane": create_mesh_plane,
    "star": create_star,
    "heart": create_heart,
    "diamond": create_diamond,
    "octahedron": create_octahedron,
    "prism": create_prism,
    "tube": create_tube,
    "ring": create_ring,
    "oval": create_oval,
    "teardrop": create_teardrop,
    "crescent": create_crescent,
    "disc": create_disc,
    "hexagon": create_hexagon,
    "octagon": create_octagon,
    "cross": create_cross,
    "arrow": create_arrow,
    "gear": create_gear,
}


class FocusedRenderWidget(QOpenGLWidget):
    """Ultra-focused OpenGL widget - transparent background, shape fills frame."""

    def __init__(self):
        super().__init__()
        self.current_mesh = None
        self.camera_distance = 2.1  # Close but with room to capture entire shape
        self.camera_pitch = 20.0    # Slight downward angle
        self.camera_yaw = -35.0     # Slight side angle

    def initializeGL(self):
        """Initialize OpenGL settings."""
        # Transparent background
        glClearColor(0.0, 0.0, 0.0, 0.0)

        # Enable depth testing
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LESS)

        # Enable smooth shading
        glShadeModel(GL_SMOOTH)

        # Enable lighting for better shape visibility
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        # Set up light - positioned to highlight shape
        light_pos = [2.0, 3.0, 2.0, 1.0]
        light_ambient = [0.4, 0.4, 0.4, 1.0]  # Brighter ambient
        light_diffuse = [1.0, 1.0, 1.0, 1.0]  # Full diffuse

        glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
        glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)

        # Enable blending for transparency
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def resizeGL(self, w, h):
        """Handle window resize."""
        if h == 0:
            h = 1
        glViewport(0, 0, w, h)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(42.0, w / h, 0.1, 100.0)  # Adjusted FOV to ensure full shape capture
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        """Render the scene."""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        # Set up camera
        camera_x = self.camera_distance * np.cos(np.radians(self.camera_pitch)) * np.sin(np.radians(self.camera_yaw))
        camera_y = self.camera_distance * np.sin(np.radians(self.camera_pitch))
        camera_z = self.camera_distance * np.cos(np.radians(self.camera_pitch)) * np.cos(np.radians(self.camera_yaw))

        gluLookAt(camera_x, camera_y, camera_z,  # Camera position
                  0, 0, 0,                        # Look at origin
                  0, 1, 0)                        # Up vector

        # Draw the mesh if loaded
        if self.current_mesh is not None:
            self._draw_mesh(self.current_mesh)

    def _draw_mesh(self, mesh):
        """Draw a mesh using its vertices and faces."""
        vertices = mesh["vertices"]
        faces = mesh["faces"]

        # Bright, vivid color for shapes
        glColor3f(0.9, 0.9, 0.95)  # Almost white with slight blue tint

        glBegin(GL_TRIANGLES)
        for face in faces:
            # Calculate face normal for lighting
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


class FocusedThumbnailGenerator:
    """Generates ultra-focused thumbnails for primitive_images directory."""

    def __init__(self):
        self.app = QApplication(sys.argv)

        # Output to primitive_images directory
        self.output_dir = Path("primitive_images")

        # Create focused render widget
        self.widget = FocusedRenderWidget()
        self.widget.resize(512, 512)  # Square for better framing
        self.widget.show()

        # List of shapes to generate
        self.shapes_to_generate = list(SHAPE_CREATORS.keys())
        self.current_index = 0

        print(f"Focused Thumbnail Generator for primitive_images")
        print(f"=" * 50)
        print(f"Generating {len(self.shapes_to_generate)} focused thumbnails")
        print(f"Output: {self.output_dir.absolute()}")
        print(f"=" * 50)

    def start(self):
        """Start generating thumbnails."""
        # Wait for widget to initialize
        QTimer.singleShot(300, self.process_next_shape)
        return self.app.exec_()

    def process_next_shape(self):
        """Process the next shape in the list."""
        if self.current_index >= len(self.shapes_to_generate):
            print("\n" + "=" * 50)
            print("All focused thumbnails generated successfully!")
            print("=" * 50)
            self.app.quit()
            return

        shape_name = self.shapes_to_generate[self.current_index]
        print(f"[{self.current_index + 1:2d}/{len(self.shapes_to_generate)}] {shape_name:20s}", end=" ... ")

        # Create the mesh object
        creator_func = SHAPE_CREATORS[shape_name]
        mesh_obj = creator_func()

        # Extract mesh data from MeshObject
        # Convert vertices to proper shape (N, 3)
        vertices = mesh_obj.vertices.reshape(-1, 3)
        # Convert indices to faces (triangles)
        indices = mesh_obj.indices.reshape(-1, 3)

        mesh = {
            "vertices": vertices,
            "faces": indices
        }

        # Load mesh into widget
        self.widget.set_mesh(mesh)

        # Force render
        self.widget.update()
        self.widget.repaint()

        # Schedule screenshot
        QTimer.singleShot(100, lambda: self.capture_screenshot(shape_name))

    def capture_screenshot(self, shape_name):
        """Capture the current view as an image."""
        # Grab framebuffer
        image = self.widget.grabFramebuffer()

        # Save as PNG with transparency
        output_path = self.output_dir / f"{shape_name}_icon.png"
        success = image.save(str(output_path), "PNG", 95)  # High quality

        if success:
            print(f"✓")
        else:
            print(f"✗ FAILED")

        # Move to next shape
        self.current_index += 1
        QTimer.singleShot(50, self.process_next_shape)


if __name__ == "__main__":
    generator = FocusedThumbnailGenerator()
    sys.exit(generator.start())
