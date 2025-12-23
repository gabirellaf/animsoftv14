import sys
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QLabel, QOpenGLWidget,
    QSlider, QDialog, QDialogButtonBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QSurfaceFormat
from OpenGL.GL import *
from OpenGL.GLU import *


sys.path.insert(0, '/Users/gabiflores/animsoftv14/Character/CharacterWindow')


from testing_playgrounds.brushes.primitives.cube_primitive import create_cube
from testing_playgrounds.brushes.primitives.cylinder_primitive import create_cylinder
from testing_playgrounds.brushes.primitives.pyramid_primitive import create_pyramid

# Import brush modules
from testing_playgrounds.brushes import inflate, push, pull


class BrushViewport(QOpenGLWidget):
    """3D viewport for testing sculpt brushes using PyOpenGL."""

    def __init__(self, brush_panel=None):
        fmt = QSurfaceFormat()
        fmt.setVersion(2, 1)
        fmt.setDepthBufferSize(24)
        QSurfaceFormat.setDefaultFormat(fmt)

        super().__init__()

        self.objects = []
        self.selected_object = None
        self.brush_panel = brush_panel

        # Camera setup - front-facing view
        self.camera_distance = 8.0
        self.camera_rot_x = 0.0  # Looking straight (no tilt)
        self.camera_rot_y = 0.0  # Front view

        # Brush state
        self.current_brush = None
        self.brush_radius = 0.5
        self.brush_strength = 0.5
        self.brush_falloff = 0.5
        self.is_brushing = False
        self.brush_cursor_pos = None
        self.brush_cursor_normal = None

        # Mouse tracking
        self.last_mouse_pos = None
        self.mouse_world_pos = None

        # Cached matrices for raycasting
        self.cached_projection = None
        self.cached_modelview = None
        self.cached_viewport = None

        self.setMinimumSize(800, 600)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMouseTracking(True)

    def initializeGL(self):
        """Initialize OpenGL and load primitives."""
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.15, 0.15, 0.15, 1.0)

        # Enable lighting for 3D appearance
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        # Set up light
        glLightfv(GL_LIGHT0, GL_POSITION, [5.0, 5.0, 5.0, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.8, 0.8, 0.8, 1.0])

        cube = create_cube("Cube")
        cube.position = np.array([-2.5, 0.0, 0.0], dtype=np.float32)

        cylinder = create_cylinder("Cylinder")
        cylinder.position = np.array([0.0, 0.0, 0.0], dtype=np.float32)

        pyramid = create_pyramid("Pyramid")
        pyramid.position = np.array([2.5, 0.0, 0.0], dtype=np.float32)

        self.objects = [cube, cylinder, pyramid]

        print(f"[BrushViewport] Loaded {len(self.objects)} primitives")
        for obj in self.objects:
            vert_count = len(obj.vertices) // 3
            tri_count = len(obj.indices) // 3
            print(f"  - {obj.name}: {vert_count} verts, {tri_count} tris")

    def paintGL(self):
        """Render the scene using fixed-function pipeline."""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspect = self.width() / max(self.height(), 1)
        gluPerspective(45.0, aspect, 0.1, 100.0)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        glTranslatef(0, 0, -self.camera_distance)
        glRotatef(self.camera_rot_x, 1, 0, 0)
        glRotatef(self.camera_rot_y, 0, 1, 0)

        # Cache matrices for raycasting
        self.cached_projection = glGetDoublev(GL_PROJECTION_MATRIX)
        self.cached_modelview = glGetDoublev(GL_MODELVIEW_MATRIX)
        self.cached_viewport = glGetIntegerv(GL_VIEWPORT)

        for obj in self.objects:
            self._draw_object(obj)

        # Draw brush cursor
        if self.brush_cursor_pos is not None and self.current_brush:
            self._draw_brush_cursor()

    def _draw_object(self, obj):
        """Draw a single object."""
        glPushMatrix()

        glTranslatef(obj.position[0], obj.position[1], obj.position[2])
        glRotatef(obj.rotation[0], 1, 0, 0)
        glRotatef(obj.rotation[1], 0, 1, 0)
        glRotatef(obj.rotation[2], 0, 0, 1)
        glScalef(obj.scale[0], obj.scale[1], obj.scale[2])

        if obj == self.selected_object:
            glColor3f(1.0, 0.8, 0.0)
        else:
            glColor3f(0.8, 0.8, 0.9)

        glBegin(GL_TRIANGLES)
        vertices_flat = obj.vertices.reshape(-1, 3)
        for i in range(0, len(obj.indices), 3):
            idx0 = obj.indices[i]
            idx1 = obj.indices[i + 1]
            idx2 = obj.indices[i + 2]

            v0 = vertices_flat[idx0]
            v1 = vertices_flat[idx1]
            v2 = vertices_flat[idx2]

            normal = np.cross(v1 - v0, v2 - v0)
            norm_len = np.linalg.norm(normal)
            if norm_len > 0:
                normal = normal / norm_len
            glNormal3f(normal[0], normal[1], normal[2])

            glVertex3f(v0[0], v0[1], v0[2])
            glVertex3f(v1[0], v1[1], v1[2])
            glVertex3f(v2[0], v2[1], v2[2])
        glEnd()

        if obj == self.selected_object:
            glDisable(GL_DEPTH_TEST)
            glLineWidth(3.0)
            glColor3f(1.0, 1.0, 0.0)
            glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)

            glBegin(GL_TRIANGLES)
            for i in range(0, len(obj.indices), 3):
                idx0 = obj.indices[i]
                idx1 = obj.indices[i + 1]
                idx2 = obj.indices[i + 2]

                v0 = vertices_flat[idx0]
                v1 = vertices_flat[idx1]
                v2 = vertices_flat[idx2]

                glVertex3f(v0[0], v0[1], v0[2])
                glVertex3f(v1[0], v1[1], v1[2])
                glVertex3f(v2[0], v2[1], v2[2])
            glEnd()

            glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
            glLineWidth(1.0)
            glEnable(GL_DEPTH_TEST)

        glPopMatrix()

    def resizeGL(self, width, height):
        """Handle viewport resize."""
        glViewport(0, 0, width, height)

    def mousePressEvent(self, event):
        """Handle mouse clicks for selection and brushing."""
        if event.button() == Qt.LeftButton:
            # Ensure we have cached matrices by forcing a repaint first
            if self.cached_projection is None:
                self.update()
                self.repaint()

            if self.current_brush and self.selected_object:
                # Start brushing
                self.is_brushing = True
                self.last_mouse_pos = (event.x(), event.y())
                self._apply_brush(event.x(), event.y())
            else:
                # Selection mode
                self._handle_selection(event.x(), event.y())

    def mouseReleaseEvent(self, event):
        """Handle mouse release."""
        if event.button() == Qt.LeftButton:
            self.is_brushing = False
            self.last_mouse_pos = None

    def mouseMoveEvent(self, event):
        """Handle mouse movement for brush cursor and brushing."""
        if self.current_brush and self.selected_object:
            # Update brush cursor position
            hit_info = self._raycast(event.x(), event.y())
            if hit_info:
                self.brush_cursor_pos = hit_info['position']
                self.brush_cursor_normal = hit_info['normal']
            else:
                self.brush_cursor_pos = None
                self.brush_cursor_normal = None

            # Apply brush if dragging
            if self.is_brushing:
                self._apply_brush(event.x(), event.y())

            self.update()

    def keyPressEvent(self, event):
        """Handle arrow key rotation."""
        if self.selected_object is None:
            return

        rotation_step = 15.0

        if event.key() == Qt.Key_Left:
            self.selected_object.rotation[1] -= rotation_step
        elif event.key() == Qt.Key_Right:
            self.selected_object.rotation[1] += rotation_step
        elif event.key() == Qt.Key_Up:
            self.selected_object.rotation[0] -= rotation_step
        elif event.key() == Qt.Key_Down:
            self.selected_object.rotation[0] += rotation_step

        self.update()

    def _handle_selection(self, x, y):
        """Select object using raycasting."""
        print(f"[DEBUG] Click at screen pos ({x}, {y})")
        hit_info = self._raycast(x, y)
        if hit_info:
            self.selected_object = hit_info['object']
            print(f"[BrushViewport] Selected: {self.selected_object.name} at distance {hit_info['distance']:.2f}")
        else:
            self.selected_object = None
            print(f"[BrushViewport] No hit detected - selection cleared")
        self.update()

    def _raycast(self, screen_x, screen_y):
        """Perform raycasting to find intersection with objects."""
        # Get ray from camera through screen point
        ray_origin, ray_dir = self._screen_to_ray(screen_x, screen_y)

        # Check if ray generation was successful
        if ray_origin is None or ray_dir is None:
            print("[DEBUG] Ray generation failed")
            return None

        print(f"[DEBUG] Ray: origin={ray_origin[:3]}, dir={ray_dir[:3]}")

        closest_hit = None
        closest_distance = float('inf')

        for obj in self.objects:
            hit = self._ray_intersect_mesh(ray_origin, ray_dir, obj)
            if hit:
                print(f"[DEBUG] Hit {obj.name} at distance {hit['distance']:.2f}")
            if hit and hit['distance'] < closest_distance:
                closest_distance = hit['distance']
                closest_hit = hit
                closest_hit['object'] = obj

        if not closest_hit:
            print("[DEBUG] No hits on any object")

        return closest_hit

    def _screen_to_ray(self, screen_x, screen_y):
        """Convert screen coordinates to a ray in world space."""
        # Use cached matrices from last paintGL call
        if self.cached_projection is None or self.cached_modelview is None or self.cached_viewport is None:
            print("[DEBUG] Cached matrices not available yet")
            return None, None

        # Make context current for OpenGL calls
        self.makeCurrent()

        # Convert to OpenGL coordinates (flip Y)
        y = self.cached_viewport[3] - screen_y

        try:
            # Unproject near and far points
            near_point = gluUnProject(screen_x, y, 0.0, self.cached_modelview, self.cached_projection, self.cached_viewport)
            far_point = gluUnProject(screen_x, y, 1.0, self.cached_modelview, self.cached_projection, self.cached_viewport)

            # Calculate ray direction
            ray_origin = np.array(near_point, dtype=np.float32)
            ray_dir = np.array(far_point, dtype=np.float32) - ray_origin
            ray_dir = ray_dir / np.linalg.norm(ray_dir)

            return ray_origin, ray_dir
        except Exception as e:
            print(f"[DEBUG] Error in _screen_to_ray: {e}")
            return None, None

    def _ray_intersect_mesh(self, ray_origin, ray_dir, obj):
        """Test ray intersection with a mesh object."""
        vertices_flat = obj.vertices.reshape(-1, 3)

        # Transform vertices to world space
        transform = self._get_object_transform(obj)

        closest_hit = None
        closest_distance = float('inf')

        print(f"[DEBUG] Testing {obj.name} with {len(obj.indices)//3} triangles at pos {obj.position}")

        # Print first triangle for debugging
        if len(obj.indices) >= 3:
            idx0, idx1, idx2 = obj.indices[0], obj.indices[1], obj.indices[2]
            v0 = vertices_flat[idx0]
            v1 = vertices_flat[idx1]
            v2 = vertices_flat[idx2]
            v0_world = self._transform_point(v0, transform)
            v1_world = self._transform_point(v1, transform)
            v2_world = self._transform_point(v2, transform)
            print(f"[DEBUG]   First triangle in world space:")
            print(f"[DEBUG]     v0: {v0_world}")
            print(f"[DEBUG]     v1: {v1_world}")
            print(f"[DEBUG]     v2: {v2_world}")

        for i in range(0, len(obj.indices), 3):
            idx0 = obj.indices[i]
            idx1 = obj.indices[i + 1]
            idx2 = obj.indices[i + 2]

            v0 = vertices_flat[idx0]
            v1 = vertices_flat[idx1]
            v2 = vertices_flat[idx2]

            # Transform to world space
            v0_world = self._transform_point(v0, transform)
            v1_world = self._transform_point(v1, transform)
            v2_world = self._transform_point(v2, transform)

            # Ray-triangle intersection
            hit = self._ray_triangle_intersect(ray_origin, ray_dir, v0_world, v1_world, v2_world)
            if hit and hit['distance'] < closest_distance:
                closest_distance = hit['distance']
                closest_hit = hit

        if closest_hit:
            print(f"[DEBUG]   -> Closest hit at distance {closest_distance:.3f}")

        return closest_hit

    def _ray_triangle_intersect(self, ray_origin, ray_dir, v0, v1, v2):
        """Möller-Trumbore ray-triangle intersection."""
        epsilon = 1e-6

        edge1 = v1 - v0
        edge2 = v2 - v0
        h = np.cross(ray_dir, edge2)
        a = np.dot(edge1, h)

        if abs(a) < epsilon:
            return None

        f = 1.0 / a
        s = ray_origin - v0
        u = f * np.dot(s, h)

        if u < 0.0 or u > 1.0:
            return None

        q = np.cross(s, edge1)
        v = f * np.dot(ray_dir, q)

        if v < 0.0 or u + v > 1.0:
            return None

        t = f * np.dot(edge2, q)

        if t > epsilon:
            intersection_point = ray_origin + ray_dir * t
            normal = np.cross(edge1, edge2)
            normal = normal / np.linalg.norm(normal)

            return {
                'distance': t,
                'position': intersection_point,
                'normal': normal
            }

        return None

    def _get_object_transform(self, obj):
        """Get transformation matrix for an object."""
        # Build transformation matrix
        pos = obj.position
        rot = obj.rotation
        scale = obj.scale

        # Translation
        T = np.eye(4, dtype=np.float32)
        T[0, 3] = pos[0]
        T[1, 3] = pos[1]
        T[2, 3] = pos[2]

        # Rotation (X, Y, Z)
        rx = np.radians(rot[0])
        ry = np.radians(rot[1])
        rz = np.radians(rot[2])

        Rx = np.eye(4, dtype=np.float32)
        Rx[1, 1] = np.cos(rx)
        Rx[1, 2] = -np.sin(rx)
        Rx[2, 1] = np.sin(rx)
        Rx[2, 2] = np.cos(rx)

        Ry = np.eye(4, dtype=np.float32)
        Ry[0, 0] = np.cos(ry)
        Ry[0, 2] = np.sin(ry)
        Ry[2, 0] = -np.sin(ry)
        Ry[2, 2] = np.cos(ry)

        Rz = np.eye(4, dtype=np.float32)
        Rz[0, 0] = np.cos(rz)
        Rz[0, 1] = -np.sin(rz)
        Rz[1, 0] = np.sin(rz)
        Rz[1, 1] = np.cos(rz)

        # Scale
        S = np.eye(4, dtype=np.float32)
        S[0, 0] = scale[0]
        S[1, 1] = scale[1]
        S[2, 2] = scale[2]

        return T @ Rz @ Ry @ Rx @ S

    def _transform_point(self, point, matrix):
        """Transform a 3D point by a 4x4 matrix."""
        point_h = np.array([point[0], point[1], point[2], 1.0], dtype=np.float32)
        transformed = matrix @ point_h
        return transformed[:3]

    def _apply_brush(self, x, y):
        """Apply the current brush at the given screen position."""
        if not self.selected_object or not self.current_brush:
            return

        hit_info = self._raycast(x, y)
        if not hit_info:
            return

        hit_pos = hit_info['position']
        hit_normal = hit_info['normal']
        transform = self._get_object_transform(self.selected_object)

        # Call appropriate brush module
        if self.current_brush == 'inflate':
            inflate.apply(self.selected_object, hit_pos, hit_normal, transform,
                         self.brush_radius, self.brush_strength, self.brush_falloff)
        elif self.current_brush == 'push':
            push.apply(self.selected_object, hit_pos, hit_normal, transform,
                      self.brush_radius, self.brush_strength, self.brush_falloff)
        elif self.current_brush == 'pull':
            pull.apply(self.selected_object, hit_pos, hit_normal, transform,
                      self.brush_radius, self.brush_strength, self.brush_falloff)

        self.update()

    def _draw_brush_cursor(self):
        """Draw brush cursor circle at cursor position."""
        if self.brush_cursor_pos is None or self.brush_cursor_normal is None:
            return

        glDisable(GL_DEPTH_TEST)
        glLineWidth(2.0)
        glColor3f(0.0, 1.0, 1.0)  # Cyan cursor

        # Create a circle perpendicular to the surface normal
        center = self.brush_cursor_pos
        normal = self.brush_cursor_normal

        # Create tangent vectors
        if abs(normal[1]) < 0.9:
            tangent1 = np.cross(normal, np.array([0, 1, 0], dtype=np.float32))
        else:
            tangent1 = np.cross(normal, np.array([1, 0, 0], dtype=np.float32))

        tangent1 = tangent1 / np.linalg.norm(tangent1)
        tangent2 = np.cross(normal, tangent1)
        tangent2 = tangent2 / np.linalg.norm(tangent2)

        # Draw circle
        segments = 32
        glBegin(GL_LINE_LOOP)
        for i in range(segments):
            angle = 2.0 * np.pi * i / segments
            offset = (tangent1 * np.cos(angle) + tangent2 * np.sin(angle)) * self.brush_radius
            point = center + offset
            glVertex3f(point[0], point[1], point[2])
        glEnd()

        glLineWidth(1.0)
        glEnable(GL_DEPTH_TEST)


class BrushPanel(QWidget):
    """Left panel with brush selection buttons and settings."""

    def __init__(self, viewport):
        super().__init__()
        self.viewport = viewport
        self.current_brush = None

        self.setMaximumWidth(200)
        self.setStyleSheet("""
            QWidget {
                background-color: #2a2a2a;
            }
            QPushButton {
                background-color: #3a3a3a;
                color: #ffffff;
                border: 2px solid #4a4a4a;
                border-radius: 5px;
                padding: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
                border-color: #5a5a5a;
            }
            QPushButton:pressed {
                background-color: #2a2a2a;
            }
            QPushButton.active {
                background-color: #ff8800;
                border-color: #ffaa00;
            }
            QLabel {
                color: #ffffff;
                font-size: 11px;
                padding: 2px;
            }
            QSlider::groove:horizontal {
                background: #3a3a3a;
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #5a9fd4;
                width: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # Title
        title = QLabel("SCULPT BRUSHES")
        title.setStyleSheet("font-size: 13px; font-weight: bold; padding: 5px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Brush buttons
        self.inflate_btn = QPushButton("INFLATE")
        self.inflate_btn.clicked.connect(lambda: self._select_brush("inflate"))
        layout.addWidget(self.inflate_btn)

        self.push_btn = QPushButton("PUSH")
        self.push_btn.clicked.connect(lambda: self._select_brush("push"))
        layout.addWidget(self.push_btn)

        self.pull_btn = QPushButton("PULL")
        self.pull_btn.clicked.connect(lambda: self._select_brush("pull"))
        layout.addWidget(self.pull_btn)

        self.buttons = {
            "inflate": self.inflate_btn,
            "push": self.push_btn,
            "pull": self.pull_btn
        }

        # Brush settings section
        settings_label = QLabel("BRUSH SETTINGS")
        settings_label.setStyleSheet("font-size: 12px; font-weight: bold; padding: 8px 0 4px 0;")
        layout.addWidget(settings_label)

        # Settings container with background
        settings_widget = QWidget()
        settings_widget.setStyleSheet("background-color: #333333; border-radius: 5px; padding: 5px;")
        settings_layout = QVBoxLayout()
        settings_layout.setContentsMargins(8, 8, 8, 8)
        settings_layout.setSpacing(10)

        # Radius slider
        radius_label = QLabel("Radius: 0.50")
        settings_layout.addWidget(radius_label)
        self.radius_slider = QSlider(Qt.Horizontal)
        self.radius_slider.setMinimum(10)
        self.radius_slider.setMaximum(200)
        self.radius_slider.setValue(50)
        self.radius_slider.valueChanged.connect(lambda v: self._update_radius(v, radius_label))
        settings_layout.addWidget(self.radius_slider)

        # Strength slider
        strength_label = QLabel("Strength: 0.50")
        settings_layout.addWidget(strength_label)
        self.strength_slider = QSlider(Qt.Horizontal)
        self.strength_slider.setMinimum(1)
        self.strength_slider.setMaximum(100)
        self.strength_slider.setValue(50)
        self.strength_slider.valueChanged.connect(lambda v: self._update_strength(v, strength_label))
        settings_layout.addWidget(self.strength_slider)

        # Falloff slider
        falloff_label = QLabel("Falloff: 0.50")
        settings_layout.addWidget(falloff_label)
        self.falloff_slider = QSlider(Qt.Horizontal)
        self.falloff_slider.setMinimum(1)
        self.falloff_slider.setMaximum(100)
        self.falloff_slider.setValue(50)
        self.falloff_slider.valueChanged.connect(lambda v: self._update_falloff(v, falloff_label))
        settings_layout.addWidget(self.falloff_slider)

        settings_widget.setLayout(settings_layout)
        layout.addWidget(settings_widget)

        # Subdivide button
        subdivide_label = QLabel("MESH TOOLS")
        subdivide_label.setStyleSheet("font-size: 12px; font-weight: bold; padding: 8px 0 4px 0;")
        layout.addWidget(subdivide_label)

        self.subdivide_btn = QPushButton("Subdivide...")
        self.subdivide_btn.clicked.connect(self._show_subdivide_dialog)
        layout.addWidget(self.subdivide_btn)

        layout.addStretch()

        # Instructions
        instructions = QLabel("Click shape to select\nArrow keys to rotate\nSelect brush to sculpt")
        instructions.setAlignment(Qt.AlignCenter)
        instructions.setStyleSheet("color: #888888; font-size: 9px; padding: 5px;")
        layout.addWidget(instructions)

        self.setLayout(layout)

    def _select_brush(self, brush_name):
        """Select a brush and update UI."""
        self.current_brush = brush_name
        self.viewport.current_brush = brush_name

        for name, btn in self.buttons.items():
            if name == brush_name:
                btn.setProperty("class", "active")
                btn.setStyleSheet(btn.styleSheet())
            else:
                btn.setProperty("class", "")
                btn.setStyleSheet(btn.styleSheet())

        print(f"[BrushPanel] Selected brush: {brush_name}")

    def _update_radius(self, value, label):
        """Update brush radius."""
        radius = value / 100.0
        self.viewport.brush_radius = radius
        label.setText(f"Radius: {radius:.2f}")

    def _update_strength(self, value, label):
        """Update brush strength."""
        strength = value / 100.0
        self.viewport.brush_strength = strength
        label.setText(f"Strength: {strength:.2f}")

    def _update_falloff(self, value, label):
        """Update brush falloff."""
        falloff = value / 100.0
        self.viewport.brush_falloff = falloff
        label.setText(f"Falloff: {falloff:.2f}")

    def _show_subdivide_dialog(self):
        """Show subdivision dialog."""
        if not self.viewport.selected_object:
            print("[BrushPanel] No object selected for subdivision")
            return

        dialog = SubdivideDialog(self.viewport.selected_object, self)
        if dialog.exec_() == QDialog.Accepted:
            self.viewport.update()


class SubdivideDialog(QDialog):
    """Dialog for adjusting mesh subdivision."""

    def __init__(self, mesh_object, parent=None):
        super().__init__(parent)
        self.mesh_object = mesh_object
        self.original_vertices = mesh_object.vertices.copy()
        self.original_indices = mesh_object.indices.copy()

        self.setWindowTitle("Subdivide Mesh")
        self.setModal(True)
        self.setMinimumWidth(300)

        layout = QVBoxLayout()

        # Info label
        info_label = QLabel(f"Subdividing: {mesh_object.name}")
        info_label.setStyleSheet("font-weight: bold; padding: 5px;")
        layout.addWidget(info_label)

        # Subdivision level slider
        self.level_label = QLabel("Subdivision Level: 0")
        layout.addWidget(self.level_label)

        self.level_slider = QSlider(Qt.Horizontal)
        self.level_slider.setMinimum(0)
        self.level_slider.setMaximum(3)
        self.level_slider.setValue(0)
        self.level_slider.valueChanged.connect(self._update_subdivision)
        layout.addWidget(self.level_slider)

        # Vertex count display
        self.vertex_label = QLabel(self._get_vertex_count_text())
        self.vertex_label.setStyleSheet("color: #888888; font-size: 10px; padding: 5px;")
        layout.addWidget(self.vertex_label)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def _get_vertex_count_text(self):
        """Get text showing vertex/triangle count."""
        vert_count = len(self.mesh_object.vertices) // 3
        tri_count = len(self.mesh_object.indices) // 3
        return f"Vertices: {vert_count} | Triangles: {tri_count}"

    def _update_subdivision(self, level):
        """Update subdivision level."""
        self.level_label.setText(f"Subdivision Level: {level}")

        # Reset to original
        self.mesh_object.vertices = self.original_vertices.copy()
        self.mesh_object.indices = self.original_indices.copy()

        # Apply subdivision
        for i in range(level):
            self._subdivide_once()

        self.vertex_label.setText(self._get_vertex_count_text())

    def _subdivide_once(self):
        """Perform one iteration of subdivision."""
        vertices_flat = self.mesh_object.vertices.reshape(-1, 3)
        new_vertices = list(vertices_flat)
        new_indices = []

        edge_midpoints = {}

        def get_midpoint(idx1, idx2):
            """Get or create midpoint between two vertices."""
            edge = tuple(sorted([idx1, idx2]))
            if edge not in edge_midpoints:
                v1 = vertices_flat[idx1]
                v2 = vertices_flat[idx2]
                midpoint = (v1 + v2) / 2.0
                edge_midpoints[edge] = len(new_vertices)
                new_vertices.append(midpoint)
            return edge_midpoints[edge]

        # Subdivide each triangle into 4 triangles
        for i in range(0, len(self.mesh_object.indices), 3):
            idx0 = self.mesh_object.indices[i]
            idx1 = self.mesh_object.indices[i + 1]
            idx2 = self.mesh_object.indices[i + 2]

            mid01 = get_midpoint(idx0, idx1)
            mid12 = get_midpoint(idx1, idx2)
            mid20 = get_midpoint(idx2, idx0)

            # Create 4 new triangles
            new_indices.extend([idx0, mid01, mid20])
            new_indices.extend([idx1, mid12, mid01])
            new_indices.extend([idx2, mid20, mid12])
            new_indices.extend([mid01, mid12, mid20])

        self.mesh_object.vertices = np.array(new_vertices, dtype=np.float32).flatten()
        self.mesh_object.indices = np.array(new_indices, dtype=np.int32)

    def reject(self):
        """Restore original mesh on cancel."""
        self.mesh_object.vertices = self.original_vertices
        self.mesh_object.indices = self.original_indices
        super().reject()


class BrushTestWindow(QMainWindow):
    """Main window for testing sculpt brushes."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sculpt Brush Test Environment")
        self.setMinimumSize(1200, 700)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #202020;
            }
        """)

        central_widget = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Create viewport first
        self.viewport = BrushViewport()

        # Create panel with viewport reference
        self.brush_panel = BrushPanel(self.viewport)

        main_layout.addWidget(self.brush_panel)
        main_layout.addWidget(self.viewport, stretch=1)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        print("\n" + "="*70)
        print("SCULPT BRUSH TEST ENVIRONMENT")
        print("="*70)
        print("Controls:")
        print("  - Click on a shape to select it (raycasting)")
        print("  - Selected shape has bright yellow outline")
        print("  - Arrow keys to rotate selected shape (15° per press)")
        print("  - Select a brush (Inflate/Push/Pull) and click-drag to sculpt")
        print("  - Adjust brush settings with sliders")
        print("  - Use 'Subdivide...' to add geometry for better sculpting")
        print("="*70 + "\n")


def main():
    app = QApplication(sys.argv)
    window = BrushTestWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
