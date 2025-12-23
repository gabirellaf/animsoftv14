"""
Ultra-simple grid widget using PyOpenGL directly (no ModernGL).
This should work on macOS without framebuffer issues.
"""

from PyQt5.QtWidgets import QOpenGLWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QSurfaceFormat
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np

from selection.raycaster import Raycaster
from selection.selection_manager import SelectionManager
from gizmo.gizmo_manager_pyopengl import GizmoManagerPyOpenGL
from ui.context_menus.object_context_menu import ObjectContextMenu
from preset_saving.preset_saver import PresetSaver


class SimpleObject:
    """Simple object wrapper for raycasting compatibility."""
    def __init__(self, obj_id, obj_type, position, vertices=None, indices=None, normals=None):
        self.id = obj_id
        self.type = obj_type
        self.position = position
        # Transform attributes
        self.rotation = np.array([0, 0, 0], dtype=np.float32)  # Rotation in degrees (X, Y, Z)
        self.scale = np.array([1, 1, 1], dtype=np.float32)     # Scale factors (X, Y, Z)
        # Mesh data for saving
        self.vertices = vertices if vertices is not None else []
        self.indices = indices if indices is not None else []
        self.normals = normals if normals is not None else []


class SimpleGridWidget(QOpenGLWidget):
    def __init__(self, state_manager=None, preset_creator_panel=None):
        super().__init__()

        # Core systems
        self.state_manager = state_manager
        self.preset_creator_panel = preset_creator_panel

        # Set OpenGL format - use compatibility profile for fixed-function pipeline
        fmt = QSurfaceFormat()
        fmt.setVersion(2, 1)  # OpenGL 2.1 supports fixed-function
        fmt.setDepthBufferSize(24)
        self.setFormat(fmt)

        # Camera
        self.rot_x = 45.0
        self.rot_y = 45.0
        self.distance = 15.0
        self.pan_x = 0.0
        self.pan_y = 0.0

        # Mouse tracking
        self.last_mouse_pos = None
        self.dragging = False

        # Object management
        self.objects = []  # List of dicts: {'type': str, 'id': int, 'position': [x,y,z]}
        self.next_id = 1
        self.selected_id = None

        # Selection system
        self.raycaster = Raycaster(self)
        self.selection_manager = SelectionManager(event_bus=None)

        # Movement state for click-and-drag object movement
        self.moving_object = False
        self.drag_start_world_pos = None  # World position where drag started

        # Gizmo system (initialized after OpenGL context is ready)
        self.gizmo = None
        self.gizmo_enabled = True  # Track gizmo visibility

        # Copy/paste clipboard
        self.clipboard = None  # Stores copied object data

        # Undo/redo history
        self.undo_stack = []  # Stack of previous states
        self.redo_stack = []  # Stack of undone states
        self.max_undo_history = 50  # Limit history size

        self.setFocusPolicy(Qt.ClickFocus)
        self.setMouseTracking(True)
        print("SimpleGridWidget: Created")

    # ================================================================
    #                           MATRICES (for Raycaster)
    # ================================================================

    def _projection_matrix(self):
        """Return projection matrix as numpy array."""
        aspect = self.width() / max(1, self.height())
        fov = np.radians(45.0)
        near, far = 0.01, 2000.0

        f = 1.0 / np.tan(fov / 2.0)

        return np.array([
            [f / aspect, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (far + near) / (near - far), (2 * far * near) / (near - far)],
            [0, 0, -1, 0],
        ], dtype=np.float32)

    def _view_matrix(self):
        """Return view matrix as numpy array."""
        rx = np.radians(self.rot_x)
        ry = np.radians(self.rot_y)

        cosx, sinx = np.cos(rx), np.sin(rx)
        cosy, siny = np.cos(ry), np.sin(ry)

        rot_x = np.array([
            [1, 0, 0, 0],
            [0, cosx, -sinx, 0],
            [0, sinx, cosx, 0],
            [0, 0, 0, 1],
        ], dtype=np.float32)

        rot_y = np.array([
            [cosy, 0, siny, 0],
            [0, 1, 0, 0],
            [-siny, 0, cosy, 0],
            [0, 0, 0, 1],
        ], dtype=np.float32)

        translate = np.array([
            [1, 0, 0, self.pan_x],
            [0, 1, 0, self.pan_y],
            [0, 0, 1, -self.distance],
            [0, 0, 0, 1],
        ], dtype=np.float32)

        return translate @ rot_x @ rot_y

    def _screen_to_world_ground(self, screen_x, screen_y):
        """Convert screen coordinates to world position on the Y=0 ground plane."""
        # Get matrices
        proj = self._projection_matrix()
        view = self._view_matrix()

        # Compute inverse of projection * view
        pv = proj @ view
        try:
            pv_inv = np.linalg.inv(pv)
        except np.linalg.LinAlgError:
            return None

        # Convert screen coords to normalized device coordinates (-1 to 1)
        ndc_x = (2.0 * screen_x / self.width()) - 1.0
        ndc_y = 1.0 - (2.0 * screen_y / self.height())

        # Create ray in NDC space (near and far points)
        near_ndc = np.array([ndc_x, ndc_y, -1.0, 1.0], dtype=np.float32)
        far_ndc = np.array([ndc_x, ndc_y, 1.0, 1.0], dtype=np.float32)

        # Transform to world space
        near_world = pv_inv @ near_ndc
        far_world = pv_inv @ far_ndc

        # Perspective divide
        near_world = near_world[:3] / near_world[3]
        far_world = far_world[:3] / far_world[3]

        # Ray direction
        ray_dir = far_world - near_world

        # Intersect with Y=0 plane
        if abs(ray_dir[1]) < 1e-6:
            return None  # Ray is parallel to ground

        t = -near_world[1] / ray_dir[1]
        if t < 0:
            return None  # Intersection is behind camera

        # Calculate intersection point
        world_pos = near_world + t * ray_dir
        return world_pos

    def _generate_cube_mesh(self):
        """Generate cube mesh data (vertices, indices, normals)."""
        # Cube vertices (8 corners)
        vertices = [
            [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],  # Back face
            [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]      # Front face
        ]

        # Cube indices (12 triangles = 36 indices)
        indices = [
            # Back face
            0, 1, 2, 2, 3, 0,
            # Front face
            4, 5, 6, 6, 7, 4,
            # Left face
            0, 4, 7, 7, 3, 0,
            # Right face
            1, 5, 6, 6, 2, 1,
            # Bottom face
            0, 1, 5, 5, 4, 0,
            # Top face
            3, 2, 6, 6, 7, 3
        ]

        # Normals (one per face)
        normals = [
            [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0]
        ]

        return vertices, indices, normals

    def spawn_shape(self, shape_type):
        """Spawn a shape at the origin and automatically select it."""
        # Save state before adding new object
        self.save_state()

        # Generate mesh data based on shape type
        vertices, indices, normals = self._generate_cube_mesh()  # For now, all shapes are cubes

        obj = SimpleObject(
            obj_id=self.next_id,
            obj_type=shape_type,
            position=np.array([0.0, 0.5, 0.0], dtype=np.float32),
            vertices=vertices,
            indices=indices,
            normals=normals
        )
        self.objects.append(obj)
        print(f"[SimpleGridWidget] Spawned {shape_type} with id={self.next_id}")

        # Auto-select the newly spawned shape
        self.selection_manager.select(obj.id)

        # Snap gizmo to the newly spawned object
        if self.gizmo:
            self.gizmo.snap_to_object(obj)

        self.next_id += 1
        self.update()
        return obj.id

    def spawn_shape_with_mesh(self, shape_type, mesh_data, position=None, rotation=None, scale=None):
        """
        Spawn a shape with pre-loaded mesh data.
        Used for loading preset parts with custom meshes.

        Args:
            shape_type: Type identifier (e.g., "cube", "sphere")
            mesh_data: Dict with "vertices", "indices", "normals"
            position: [x, y, z] position (defaults to [0, 0.5, 0])
            rotation: [x, y, z] rotation in degrees (defaults to [0, 0, 0])
            scale: [x, y, z] scale (defaults to [1, 1, 1])
        """
        # Save state before adding new object
        self.save_state()

        # Extract mesh data
        vertices = np.array(mesh_data.get("vertices", []), dtype=np.float32)
        indices = np.array(mesh_data.get("indices", []), dtype=np.int32)
        normals = np.array(mesh_data.get("normals", []), dtype=np.float32)

        # Set defaults for transform
        if position is None:
            position = [0.0, 0.5, 0.0]
        if rotation is None:
            rotation = [0.0, 0.0, 0.0]
        if scale is None:
            scale = [1.0, 1.0, 1.0]

        # Create object
        obj = SimpleObject(
            obj_id=self.next_id,
            obj_type=shape_type,
            position=np.array(position, dtype=np.float32),
            vertices=vertices,
            indices=indices,
            normals=normals
        )
        obj.rotation = np.array(rotation, dtype=np.float32)
        obj.scale = np.array(scale, dtype=np.float32)

        self.objects.append(obj)
        print(f"[SimpleGridWidget] Spawned {shape_type} from mesh with id={self.next_id}")

        # Auto-select the newly spawned shape
        self.selection_manager.select(obj.id)

        # Snap gizmo to the newly spawned object
        if self.gizmo:
            self.gizmo.snap_to_object(obj)

        self.next_id += 1
        self.update()
        return obj.id

    def initializeGL(self):
        print("SimpleGridWidget: initializeGL called")

        # Enable depth testing
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LESS)

        # Set clear color (dark gray)
        glClearColor(0.12, 0.12, 0.12, 1.0)

        # Initialize gizmo system
        self.gizmo = GizmoManagerPyOpenGL(self)
        self.gizmo.set_global_mode()

        print("SimpleGridWidget: OpenGL initialized")

    def resizeGL(self, w, h):
        glViewport(0, 0, w, h)
        print(f"SimpleGridWidget: resized to {w}x{h}")

    def paintGL(self):
        # Clear
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Setup projection with better clipping planes to prevent grid from being cut
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspect = self.width() / max(1, self.height())
        gluPerspective(45, aspect, 0.01, 2000.0)  # Very small near, very far far plane

        # Setup view
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glTranslatef(0, 0, -self.distance)
        glRotatef(self.rot_x, 1, 0, 0)
        glRotatef(self.rot_y, 0, 1, 0)
        glTranslatef(self.pan_x, self.pan_y, 0)

        # Draw grid
        self._draw_grid()

        # Draw axes
        self._draw_axes()

        # Draw all spawned objects with transformations
        for obj in self.objects:
            is_selected = self.selection_manager.is_selected(obj.id)

            # Apply object transformations (position, rotation, scale)
            glPushMatrix()
            glTranslatef(*obj.position)

            # Apply rotations (order: X -> Y -> Z in degrees)
            glRotatef(obj.rotation[0], 1, 0, 0)  # Rotate around X axis
            glRotatef(obj.rotation[1], 0, 1, 0)  # Rotate around Y axis
            glRotatef(obj.rotation[2], 0, 0, 1)  # Rotate around Z axis

            # Apply scale
            glScalef(*obj.scale)

            # Draw at origin since we've already translated
            origin = np.array([0.0, 0.0, 0.0], dtype=np.float32)

            if obj.type == 'cube':
                self._draw_cube(origin, is_selected)
            elif obj.type == 'sphere':
                self._draw_sphere(origin, is_selected)
            elif obj.type == 'cylinder':
                self._draw_cylinder(origin, is_selected)
            elif obj.type == 'cone':
                self._draw_cone(origin, is_selected)
            elif obj.type == 'torus':
                self._draw_torus(origin, is_selected)
            elif obj.type == 'capsule':
                self._draw_capsule(origin, is_selected)
            elif obj.type == 'pyramid':
                self._draw_pyramid(origin, is_selected)
            elif obj.type == 'half_sphere':
                self._draw_half_sphere(origin, is_selected)
            elif obj.type == 'wedge':
                self._draw_wedge(origin, is_selected)
            elif obj.type == 'mesh_plane':
                self._draw_mesh_plane(origin, is_selected)
            elif obj.type == 'star':
                self._draw_star(origin, is_selected)
            elif obj.type == 'heart':
                self._draw_heart(origin, is_selected)
            elif obj.type == 'diamond':
                self._draw_diamond(origin, is_selected)
            elif obj.type == 'octahedron':
                self._draw_octahedron(origin, is_selected)
            elif obj.type == 'prism':
                self._draw_prism(origin, is_selected)
            elif obj.type == 'tube':
                self._draw_tube(origin, is_selected)
            elif obj.type == 'ring':
                self._draw_ring(origin, is_selected)
            elif obj.type == 'oval':
                self._draw_oval(origin, is_selected)
            elif obj.type == 'teardrop':
                self._draw_teardrop(origin, is_selected)
            elif obj.type == 'crescent':
                self._draw_crescent(origin, is_selected)
            elif obj.type == 'disc':
                self._draw_disc(origin, is_selected)
            elif obj.type == 'hexagon':
                self._draw_hexagon(origin, is_selected)
            elif obj.type == 'octagon':
                self._draw_octagon(origin, is_selected)
            elif obj.type == 'cross':
                self._draw_cross(origin, is_selected)
            elif obj.type == 'arrow':
                self._draw_arrow(origin, is_selected)
            elif obj.type == 'gear':
                self._draw_gear(origin, is_selected)
            else:
                # Fallback: draw from mesh data for unknown types (preset parts)
                if len(obj.vertices) > 0 and len(obj.indices) > 0:
                    self._draw_from_mesh_data(obj, is_selected)

            glPopMatrix()

        # Draw gizmo on top (if enabled)
        if self.gizmo and self.gizmo_enabled:
            # Disable depth testing so gizmo always renders on top
            glDisable(GL_DEPTH_TEST)
            self.gizmo.draw()
            glEnable(GL_DEPTH_TEST)

        glFlush()

    def _draw_grid(self):
        """Draw a dynamically sized grid that appears infinite."""
        # Grid size scales with camera distance to always fill the view
        grid_scale = max(1.0, self.distance / 5.0)
        size = int(200 * grid_scale)  # Grid extends further when zoomed out
        spacing = 0.5

        # Enable fog for distance fade effect (makes it look infinite)
        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_LINEAR)
        glFogfv(GL_FOG_COLOR, [0.12, 0.12, 0.12, 1.0])  # Match background
        glFogf(GL_FOG_START, self.distance * 3)
        glFogf(GL_FOG_END, self.distance * 8)

        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_LINES)

        i = -size
        while i <= size:
            # Lines parallel to X
            glVertex3f(-size * spacing, 0, i * spacing)
            glVertex3f(size * spacing, 0, i * spacing)

            # Lines parallel to Z
            glVertex3f(i * spacing, 0, -size * spacing)
            glVertex3f(i * spacing, 0, size * spacing)

            i += 1

        glEnd()

        glDisable(GL_FOG)

    def _draw_axes(self):
        """Draw XYZ axes extending infinitely in both directions."""
        glLineWidth(3.0)
        glBegin(GL_LINES)

        far = 1000.0  # Very far to appear infinite

        # X axis (red) - extends in both positive and negative X
        glColor3f(1, 0, 0)
        glVertex3f(-far, 0, 0)
        glVertex3f(far, 0, 0)

        # Y axis (green) - extends in both positive and negative Y
        glColor3f(0, 1, 0.2)
        glVertex3f(0, -far, 0)
        glVertex3f(0, far, 0)

        # Z axis (blue) - extends in both positive and negative Z
        glColor3f(0.1, 0.4, 1)
        glVertex3f(0, 0, -far)
        glVertex3f(0, 0, far)

        glEnd()
        glLineWidth(1.0)

    def _draw_cube(self, position, is_selected=False):
        """Draw a simple cube at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        # Cube vertices
        vertices = [
            # Front face
            [-0.5, -0.5,  0.5],
            [ 0.5, -0.5,  0.5],
            [ 0.5,  0.5,  0.5],
            [-0.5,  0.5,  0.5],
            # Back face
            [-0.5, -0.5, -0.5],
            [ 0.5, -0.5, -0.5],
            [ 0.5,  0.5, -0.5],
            [-0.5,  0.5, -0.5],
        ]

        # Define faces (quads)
        faces = [
            [0, 1, 2, 3],  # Front
            [5, 4, 7, 6],  # Back
            [4, 0, 3, 7],  # Left
            [1, 5, 6, 2],  # Right
            [3, 2, 6, 7],  # Top
            [4, 5, 1, 0],  # Bottom
        ]

        # Face colors - white if selected, otherwise colored
        if is_selected:
            colors = [[1.0, 1.0, 1.0]] * 6  # All white when selected
        else:
            colors = [
                [0.9, 0.5, 0.5],  # Front - red tint
                [0.5, 0.9, 0.5],  # Back - green tint
                [0.5, 0.5, 0.9],  # Left - blue tint
                [0.9, 0.9, 0.5],  # Right - yellow tint
                [0.9, 0.5, 0.9],  # Top - magenta tint
                [0.5, 0.9, 0.9],  # Bottom - cyan tint
            ]

        glBegin(GL_QUADS)
        for i, face in enumerate(faces):
            glColor3f(*colors[i])
            for vertex_idx in face:
                glVertex3f(*vertices[vertex_idx])
        glEnd()

        # Draw wireframe edges for better visibility
        glColor3f(0.2, 0.2, 0.2)
        glLineWidth(2.0)

        edges = [
            [0, 1], [1, 2], [2, 3], [3, 0],  # Front
            [4, 5], [5, 6], [6, 7], [7, 4],  # Back
            [0, 4], [1, 5], [2, 6], [3, 7],  # Connecting
        ]

        glBegin(GL_LINES)
        for edge in edges:
            for vertex_idx in edge:
                glVertex3f(*vertices[vertex_idx])
        glEnd()
        glLineWidth(1.0)

        glPopMatrix()

    def _draw_sphere(self, position, is_selected=False):
        """Draw a sphere at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        # Set color - white if selected
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.5, 0.7, 0.9)  # Light blue

        # Draw sphere using latitude/longitude approach
        resolution = 16
        radius = 0.5

        # Draw sphere as triangle strips
        for i in range(resolution):
            lat0 = np.pi * (-0.5 + float(i) / resolution)
            z0 = np.sin(lat0) * radius
            r0 = np.cos(lat0) * radius

            lat1 = np.pi * (-0.5 + float(i + 1) / resolution)
            z1 = np.sin(lat1) * radius
            r1 = np.cos(lat1) * radius

            glBegin(GL_QUAD_STRIP)
            for j in range(resolution + 1):
                lon = 2 * np.pi * float(j) / resolution
                x = np.cos(lon)
                y = np.sin(lon)

                glVertex3f(x * r0, z0, y * r0)
                glVertex3f(x * r1, z1, y * r1)
            glEnd()

        # Draw wireframe for visibility
        glColor3f(0.2, 0.2, 0.2)
        glLineWidth(1.0)

        # Latitude lines
        for i in range(1, resolution):
            lat = np.pi * (-0.5 + float(i) / resolution)
            z = np.sin(lat) * radius
            r = np.cos(lat) * radius

            glBegin(GL_LINE_LOOP)
            for j in range(resolution):
                lon = 2 * np.pi * float(j) / resolution
                glVertex3f(np.cos(lon) * r, z, np.sin(lon) * r)
            glEnd()

        # Longitude lines
        for j in range(resolution):
            lon = 2 * np.pi * float(j) / resolution
            glBegin(GL_LINE_STRIP)
            for i in range(resolution + 1):
                lat = np.pi * (-0.5 + float(i) / resolution)
                z = np.sin(lat) * radius
                r = np.cos(lat) * radius
                glVertex3f(np.cos(lon) * r, z, np.sin(lon) * r)
            glEnd()

        glPopMatrix()

    def _draw_cylinder(self, position, is_selected=False):
        """Draw a cylinder at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        # Set color - white if selected
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.9, 0.7, 0.5)  # Light orange

        resolution = 20
        radius = 0.5
        height = 1.0
        half_height = height / 2

        # Draw cylinder body
        glBegin(GL_QUAD_STRIP)
        for i in range(resolution + 1):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, half_height, z)
            glVertex3f(x, -half_height, z)
        glEnd()

        # Draw top cap
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, half_height, 0)  # Center
        for i in range(resolution + 1):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, half_height, z)
        glEnd()

        # Draw bottom cap
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, -half_height, 0)  # Center
        for i in range(resolution + 1):
            angle = 2 * np.pi * (resolution - i) / resolution  # Reverse winding
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, -half_height, z)
        glEnd()

        # Draw wireframe edges
        glColor3f(0.2, 0.2, 0.2)
        glLineWidth(1.0)

        # Top circle
        glBegin(GL_LINE_LOOP)
        for i in range(resolution):
            angle = 2 * np.pi * i / resolution
            glVertex3f(np.cos(angle) * radius, half_height, np.sin(angle) * radius)
        glEnd()

        # Bottom circle
        glBegin(GL_LINE_LOOP)
        for i in range(resolution):
            angle = 2 * np.pi * i / resolution
            glVertex3f(np.cos(angle) * radius, -half_height, np.sin(angle) * radius)
        glEnd()

        # Vertical lines
        glBegin(GL_LINES)
        for i in range(0, resolution, 4):  # Draw every 4th line
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, half_height, z)
            glVertex3f(x, -half_height, z)
        glEnd()

        glPopMatrix()

    def _draw_cone(self, position, is_selected=False):
        """Draw a cone at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        resolution = 20
        radius = 0.5
        height = 1.0
        half_height = height / 2

        # Draw cone sides
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, half_height, 0)  # Apex
        for i in range(resolution + 1):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, -half_height, z)
        glEnd()

        # Draw base
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, -half_height, 0)  # Center
        for i in range(resolution + 1):
            angle = 2 * np.pi * (resolution - i) / resolution
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, -half_height, z)
        glEnd()

        # Wireframe
        glColor3f(0.2, 0.2, 0.2)
        glLineWidth(1.0)
        glBegin(GL_LINE_LOOP)
        for i in range(resolution):
            angle = 2 * np.pi * i / resolution
            glVertex3f(np.cos(angle) * radius, -half_height, np.sin(angle) * radius)
        glEnd()

        glPopMatrix()

    def _draw_torus(self, position, is_selected=False):
        """Draw a torus at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        major_resolution = 24
        minor_resolution = 16
        major_radius = 0.4
        minor_radius = 0.15

        for i in range(major_resolution):
            glBegin(GL_QUAD_STRIP)
            for j in range(minor_resolution + 1):
                for k in range(2):
                    theta = 2 * np.pi * (i + k) / major_resolution
                    phi = 2 * np.pi * j / minor_resolution

                    x = (major_radius + minor_radius * np.cos(phi)) * np.cos(theta)
                    y = minor_radius * np.sin(phi)
                    z = (major_radius + minor_radius * np.cos(phi)) * np.sin(theta)

                    glVertex3f(x, y, z)
            glEnd()

        glPopMatrix()

    def _draw_capsule(self, position, is_selected=False):
        """Draw a capsule at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        resolution = 16
        radius = 0.25
        cylinder_height = 0.5
        half_height = cylinder_height / 2

        # Draw cylinder middle
        glBegin(GL_QUAD_STRIP)
        for i in range(resolution + 1):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, half_height, z)
            glVertex3f(x, -half_height, z)
        glEnd()

        # Top hemisphere
        for i in range(resolution // 2):
            lat0 = np.pi * i / resolution
            lat1 = np.pi * (i + 1) / resolution

            glBegin(GL_QUAD_STRIP)
            for j in range(resolution + 1):
                lon = 2 * np.pi * j / resolution

                x0 = np.cos(lat0) * np.cos(lon) * radius
                y0 = np.sin(lat0) * radius + half_height
                z0 = np.cos(lat0) * np.sin(lon) * radius

                x1 = np.cos(lat1) * np.cos(lon) * radius
                y1 = np.sin(lat1) * radius + half_height
                z1 = np.cos(lat1) * np.sin(lon) * radius

                glVertex3f(x0, y0, z0)
                glVertex3f(x1, y1, z1)
            glEnd()

        # Bottom hemisphere
        for i in range(resolution // 2):
            lat0 = -np.pi * i / resolution
            lat1 = -np.pi * (i + 1) / resolution

            glBegin(GL_QUAD_STRIP)
            for j in range(resolution + 1):
                lon = 2 * np.pi * j / resolution

                x0 = np.cos(lat0) * np.cos(lon) * radius
                y0 = np.sin(lat0) * radius - half_height
                z0 = np.cos(lat0) * np.sin(lon) * radius

                x1 = np.cos(lat1) * np.cos(lon) * radius
                y1 = np.sin(lat1) * radius - half_height
                z1 = np.cos(lat1) * np.sin(lon) * radius

                glVertex3f(x0, y0, z0)
                glVertex3f(x1, y1, z1)
            glEnd()

        glPopMatrix()

    def _draw_pyramid(self, position, is_selected=False):
        """Draw a pyramid at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        # Pyramid vertices
        vertices = [
            (-0.5, -0.5, -0.5),  # 0: bottom-left-back
            (0.5, -0.5, -0.5),   # 1: bottom-right-back
            (0.5, -0.5, 0.5),    # 2: bottom-right-front
            (-0.5, -0.5, 0.5),   # 3: bottom-left-front
            (0.0, 0.5, 0.0),     # 4: apex (top center)
        ]

        # Draw triangular faces
        glBegin(GL_TRIANGLES)
        # Bottom face (2 triangles)
        glVertex3f(*vertices[0])
        glVertex3f(*vertices[1])
        glVertex3f(*vertices[2])
        glVertex3f(*vertices[2])
        glVertex3f(*vertices[3])
        glVertex3f(*vertices[0])

        # Four triangular sides
        glVertex3f(*vertices[0])
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[1])  # Back

        glVertex3f(*vertices[1])
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[2])  # Right

        glVertex3f(*vertices[2])
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[3])  # Front

        glVertex3f(*vertices[3])
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[0])  # Left
        glEnd()

        # Wireframe edges
        glColor3f(0.2, 0.2, 0.2)
        glLineWidth(1.0)
        glBegin(GL_LINES)
        # Bottom square
        for i in range(4):
            glVertex3f(*vertices[i])
            glVertex3f(*vertices[(i+1)%4])
        # Edges to apex
        for i in range(4):
            glVertex3f(*vertices[i])
            glVertex3f(*vertices[4])
        glEnd()

        glPopMatrix()

    def _draw_half_sphere(self, position, is_selected=False):
        """Draw a hemisphere at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        resolution = 16
        radius = 0.5

        # Draw hemisphere (top half only)
        for i in range(resolution // 2):
            lat0 = np.pi * i / resolution
            lat1 = np.pi * (i + 1) / resolution

            glBegin(GL_QUAD_STRIP)
            for j in range(resolution + 1):
                lon = 2 * np.pi * j / resolution

                x0 = np.cos(lat0) * np.cos(lon) * radius
                y0 = np.sin(lat0) * radius
                z0 = np.cos(lat0) * np.sin(lon) * radius

                x1 = np.cos(lat1) * np.cos(lon) * radius
                y1 = np.sin(lat1) * radius
                z1 = np.cos(lat1) * np.sin(lon) * radius

                glVertex3f(x0, y0, z0)
                glVertex3f(x1, y1, z1)
            glEnd()

        # Draw flat base
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)
        for i in range(resolution + 1):
            angle = 2 * np.pi * i / resolution
            glVertex3f(np.cos(angle) * radius, 0, np.sin(angle) * radius)
        glEnd()

        glPopMatrix()

    def _draw_wedge(self, position, is_selected=False):
        """Draw a wedge at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        # Wedge vertices
        vertices = [
            (-0.5, -0.5, -0.5),  # 0: bottom-left-back
            (0.5, -0.5, -0.5),   # 1: bottom-right-back
            (0.5, -0.5, 0.5),    # 2: bottom-right-front
            (-0.5, -0.5, 0.5),   # 3: bottom-left-front
            (-0.5, 0.5, -0.5),   # 4: top-left-back
            (-0.5, 0.5, 0.5),    # 5: top-left-front
        ]

        # Draw faces
        glBegin(GL_TRIANGLES)
        # Bottom face
        glVertex3f(*vertices[0])
        glVertex3f(*vertices[1])
        glVertex3f(*vertices[2])
        glVertex3f(*vertices[2])
        glVertex3f(*vertices[3])
        glVertex3f(*vertices[0])

        # Back triangle
        glVertex3f(*vertices[0])
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[1])

        # Front triangle
        glVertex3f(*vertices[3])
        glVertex3f(*vertices[2])
        glVertex3f(*vertices[5])
        glEnd()

        glBegin(GL_QUADS)
        # Left face
        glVertex3f(*vertices[0])
        glVertex3f(*vertices[3])
        glVertex3f(*vertices[5])
        glVertex3f(*vertices[4])

        # Sloped top
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[5])
        glVertex3f(*vertices[2])
        glVertex3f(*vertices[1])
        glEnd()

        # Wireframe
        glColor3f(0.2, 0.2, 0.2)
        glLineWidth(1.0)
        glBegin(GL_LINES)
        # Bottom rectangle
        for i in range(4):
            glVertex3f(*vertices[i])
            glVertex3f(*vertices[(i+1)%4])
        # Vertical edges
        glVertex3f(*vertices[0])
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[3])
        glVertex3f(*vertices[5])
        # Top edge
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[5])
        # Diagonal edges
        glVertex3f(*vertices[1])
        glVertex3f(*vertices[4])
        glVertex3f(*vertices[2])
        glVertex3f(*vertices[5])
        glEnd()

        glPopMatrix()

    def _draw_mesh_plane(self, position, is_selected=False):
        """Draw a subdivided mesh plane at the given position."""
        glPushMatrix()
        glTranslatef(*position)

        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        subdivisions = 10
        size = 1.0

        # Draw grid of quads
        for i in range(subdivisions):
            for j in range(subdivisions):
                x0 = (j / subdivisions - 0.5) * size
                z0 = (i / subdivisions - 0.5) * size
                x1 = ((j + 1) / subdivisions - 0.5) * size
                z1 = ((i + 1) / subdivisions - 0.5) * size

                glBegin(GL_QUADS)
                glVertex3f(x0, 0, z0)
                glVertex3f(x1, 0, z0)
                glVertex3f(x1, 0, z1)
                glVertex3f(x0, 0, z1)
                glEnd()

        # Draw wireframe grid
        glColor3f(0.2, 0.2, 0.2)
        glLineWidth(1.0)
        for i in range(subdivisions + 1):
            t = i / subdivisions - 0.5
            glBegin(GL_LINES)
            glVertex3f(-0.5 * size, 0, t * size)
            glVertex3f(0.5 * size, 0, t * size)
            glVertex3f(t * size, 0, -0.5 * size)
            glVertex3f(t * size, 0, 0.5 * size)
            glEnd()

        glPopMatrix()

    def _draw_star(self, position, is_selected=False):
        """Draw a 3D star (simplified as spiked sphere)."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        # Draw as an octahedron with extended points for now
        size = 0.5
        vertices = [(0, size, 0), (0, -size, 0), (size*0.7, 0, 0),
                    (-size*0.7, 0, 0), (0, 0, size*0.7), (0, 0, -size*0.7)]

        glBegin(GL_TRIANGLES)
        # Draw star points as triangular faces
        for i in range(2, 6):
            glVertex3f(*vertices[0])
            glVertex3f(*vertices[i])
            glVertex3f(*vertices[(i % 4) + 2])
        for i in range(2, 6):
            glVertex3f(*vertices[1])
            glVertex3f(*vertices[(i % 4) + 2])
            glVertex3f(*vertices[i])
        glEnd()
        glPopMatrix()

    def _draw_heart(self, position, is_selected=False):
        """Draw a heart shape (simplified)."""
        # For now, draw as a rounded shape - full implementation later
        self._draw_oval(position, is_selected)

    def _draw_diamond(self, position, is_selected=False):
        """Draw a diamond/gem shape."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        # Double pyramid
        vertices = [(0, 0.3, 0), (0, -0.5, 0)]  # top and bottom apex
        resolution = 8
        # Middle ring
        for i in range(resolution):
            angle = 2 * np.pi * i / resolution
            x, z = np.cos(angle) * 0.4, np.sin(angle) * 0.4

            glBegin(GL_TRIANGLES)
            next_angle = 2 * np.pi * ((i+1) % resolution) / resolution
            nx, nz = np.cos(next_angle) * 0.4, np.sin(next_angle) * 0.4
            # Top
            glVertex3f(*vertices[0])
            glVertex3f(x, 0, z)
            glVertex3f(nx, 0, nz)
            # Bottom
            glVertex3f(*vertices[1])
            glVertex3f(nx, 0, nz)
            glVertex3f(x, 0, z)
            glEnd()

        glPopMatrix()

    def _draw_octahedron(self, position, is_selected=False):
        """Draw an octahedron."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        size = 0.5
        v = [(0,size,0), (0,-size,0), (size,0,0), (-size,0,0), (0,0,size), (0,0,-size)]

        glBegin(GL_TRIANGLES)
        faces = [(0,2,4), (0,4,3), (0,3,5), (0,5,2),
                 (1,4,2), (1,3,4), (1,5,3), (1,2,5)]
        for face in faces:
            for idx in face:
                glVertex3f(*v[idx])
        glEnd()
        glPopMatrix()

    def _draw_prism(self, position, is_selected=False):
        """Draw a hexagonal prism."""
        # Simplified - draw as hexagon extruded
        self._draw_hexagon(position, is_selected)

    def _draw_tube(self, position, is_selected=False):
        """Draw a hollow tube."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        resolution = 16
        outer_r, inner_r = 0.4, 0.25
        height = 0.5

        # Draw as two cylinders - outer and inner (inverted)
        for y in [height, -height]:
            glBegin(GL_QUAD_STRIP)
            for i in range(resolution + 1):
                angle = 2 * np.pi * i / resolution
                x_out = np.cos(angle) * outer_r
                z_out = np.sin(angle) * outer_r
                x_in = np.cos(angle) * inner_r
                z_in = np.sin(angle) * inner_r
                glVertex3f(x_out, y, z_out)
                glVertex3f(x_in, y, z_in)
            glEnd()

        glPopMatrix()

    def _draw_ring(self, position, is_selected=False):
        """Draw a thin ring."""
        # Similar to tube but flatter
        self._draw_tube(position, is_selected)

    def _draw_oval(self, position, is_selected=False):
        """Draw an oval/ellipsoid."""
        glPushMatrix()
        glTranslatef(*position)
        glScalef(1.2, 0.8, 0.8)  # Stretch to make oval
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        # Draw sphere but scaled
        resolution = 12
        for i in range(resolution):
            lat0 = np.pi * i / resolution - np.pi/2
            lat1 = np.pi * (i+1) / resolution - np.pi/2

            glBegin(GL_QUAD_STRIP)
            for j in range(resolution + 1):
                lon = 2 * np.pi * j / resolution
                for lat in [lat0, lat1]:
                    x = 0.5 * np.cos(lat) * np.cos(lon)
                    y = 0.5 * np.sin(lat)
                    z = 0.5 * np.cos(lat) * np.sin(lon)
                    glVertex3f(x, y, z)
            glEnd()

        glPopMatrix()

    def _draw_teardrop(self, position, is_selected=False):
        """Draw a teardrop shape."""
        # Simplified - draw as scaled sphere
        self._draw_oval(position, is_selected)

    def _draw_crescent(self, position, is_selected=False):
        """Draw a crescent moon shape."""
        # Simplified placeholder
        self._draw_sphere(position, is_selected)

    def _draw_disc(self, position, is_selected=False):
        """Draw a flat disc."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        resolution = 24
        radius = 0.5
        thickness = 0.05

        # Top and bottom circles
        for y in [thickness, -thickness]:
            glBegin(GL_TRIANGLE_FAN)
            glVertex3f(0, y, 0)
            for i in range(resolution + 1):
                angle = 2 * np.pi * i / resolution
                glVertex3f(np.cos(angle) * radius, y, np.sin(angle) * radius)
            glEnd()

        glPopMatrix()

    def _draw_hexagon(self, position, is_selected=False):
        """Draw a hexagonal prism."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        sides = 6
        radius = 0.4
        height = 0.2

        # Draw similar to cylinder but with 6 sides
        glBegin(GL_QUAD_STRIP)
        for i in range(sides + 1):
            angle = 2 * np.pi * i / sides
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, height, z)
            glVertex3f(x, -height, z)
        glEnd()

        # Top and bottom caps
        for y in [height, -height]:
            glBegin(GL_TRIANGLE_FAN)
            glVertex3f(0, y, 0)
            for i in range(sides + 1):
                angle = 2 * np.pi * i / sides
                glVertex3f(np.cos(angle) * radius, y, np.sin(angle) * radius)
            glEnd()

        glPopMatrix()

    def _draw_octagon(self, position, is_selected=False):
        """Draw an octagonal prism."""
        glPushMatrix()
        glTranslatef(*position)
        glScalef(1, 1, 1)
        # Reuse hexagon but with 8 sides
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        sides = 8
        radius = 0.4
        height = 0.2

        glBegin(GL_QUAD_STRIP)
        for i in range(sides + 1):
            angle = 2 * np.pi * i / sides
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            glVertex3f(x, height, z)
            glVertex3f(x, -height, z)
        glEnd()

        glPopMatrix()

    def _draw_cross(self, position, is_selected=False):
        """Draw a 3D cross/plus."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        # Draw 3 intersecting bars
        bar_length, bar_width = 0.5, 0.1

        for axis in range(3):
            glPushMatrix()
            if axis == 1: glRotatef(90, 1, 0, 0)
            elif axis == 2: glRotatef(90, 0, 1, 0)

            glBegin(GL_QUADS)
            # Simple bar
            for x in [-bar_length, bar_length]:
                for y in [-bar_width, bar_width]:
                    for z in [-bar_width, bar_width]:
                        glVertex3f(x, y, z)
            glEnd()
            glPopMatrix()

        glPopMatrix()

    def _draw_arrow(self, position, is_selected=False):
        """Draw a 3D arrow."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        # Cylinder shaft + cone head
        resolution = 12
        shaft_r = 0.1

        # Shaft
        glBegin(GL_QUAD_STRIP)
        for i in range(resolution + 1):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * shaft_r
            z = np.sin(angle) * shaft_r
            glVertex3f(x, 0.3, z)
            glVertex3f(x, -0.3, z)
        glEnd()

        # Arrow head (cone)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0.7, 0)
        for i in range(resolution + 1):
            angle = 2 * np.pi * i / resolution
            glVertex3f(np.cos(angle) * 0.2, 0.3, np.sin(angle) * 0.2)
        glEnd()

        glPopMatrix()

    def _draw_gear(self, position, is_selected=False):
        """Draw a gear shape."""
        glPushMatrix()
        glTranslatef(*position)
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)
        else:
            glColor3f(0.7, 0.7, 0.7)

        teeth = 12
        outer_r = 0.5
        inner_r = 0.3
        tooth_h = 0.1
        thickness = 0.1

        # Draw gear profile
        glBegin(GL_QUAD_STRIP)
        for i in range(teeth * 2 + 1):
            angle = np.pi * i / teeth
            r = outer_r + tooth_h if i % 2 == 0 else outer_r
            x, z = np.cos(angle) * r, np.sin(angle) * r
            glVertex3f(x, thickness, z)
            glVertex3f(x, -thickness, z)
        glEnd()

        glPopMatrix()

    def _draw_from_mesh_data(self, obj, is_selected=False):
        """
        Render a mesh from vertices/indices/normals arrays.
        Used for preset parts and custom meshes.
        Note: Position transform already applied in paintGL.
        """
        # Reshape vertices array
        verts = obj.vertices.reshape(-1, 3)

        # Check if normals exist and match vertex count
        has_normals = len(obj.normals) > 0
        if has_normals:
            norms = obj.normals.reshape(-1, 3)
            # Verify normals array size matches vertices
            has_normals = len(norms) == len(verts)

        # Set color based on selection
        if is_selected:
            glColor3f(1.0, 1.0, 1.0)  # White when selected
        else:
            glColor3f(0.7, 0.7, 0.7)  # Neutral gray

        # Render triangles
        glBegin(GL_TRIANGLES)
        for i in range(0, len(obj.indices), 3):
            i0, i1, i2 = obj.indices[i], obj.indices[i+1], obj.indices[i+2]

            # Use pre-computed normals if available and valid
            if has_normals and i0 < len(norms) and i1 < len(norms) and i2 < len(norms):
                glNormal3fv(norms[i0])
                glVertex3fv(verts[i0])

                glNormal3fv(norms[i1])
                glVertex3fv(verts[i1])

                glNormal3fv(norms[i2])
                glVertex3fv(verts[i2])
            else:
                # Compute face normal on the fly if normals missing/invalid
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

    def mousePressEvent(self, event):
        """Handle mouse press."""
        # Gizmo priority: if snapped, check if clicking axis
        if self.gizmo and self.gizmo.mode == "snapped":
            if event.button() == Qt.LeftButton:
                # Save state before gizmo transformation
                self.save_state()
                if self.gizmo.on_mouse_press(event.x(), event.y()):
                    # Gizmo captured the click — do NOT continue with object/camera logic
                    return

        self.last_mouse_pos = event.pos()
        shift_held = event.modifiers() & Qt.ShiftModifier

        # Left click - selection and movement
        if event.button() == Qt.LeftButton:
            # Convert list to dict for raycaster
            objects_dict = {obj.id: obj for obj in self.objects}
            object_id = self.raycaster.pick(event.x(), event.y(), objects_dict)

            if object_id is not None:
                # Check if clicking on an already-selected object
                already_selected = self.selection_manager.is_selected(object_id)

                if shift_held:
                    # Shift+click: toggle selection (add/remove from multi-selection)
                    self.selection_manager.select(object_id, add_to_selection=True)

                    # Update gizmo for new selection
                    if self.gizmo:
                        selected_ids = self.selection_manager.get_all_selected()
                        if selected_ids:
                            for obj in self.objects:
                                if obj.id in selected_ids:
                                    self.gizmo.snap_to_object(obj)
                                    break
                        else:
                            self.gizmo.set_global_mode()

                    self.update()
                    return  # Don't start dragging on shift+click
                else:
                    # Normal click on object
                    if not already_selected:
                        # Select this object (clears previous selection)
                        self.selection_manager.select(object_id)

                    # Start dragging the selected object(s)
                    self.selected_id = object_id
                    self.moving_object = True
                    self.drag_start_world_pos = self._screen_to_world_ground(event.x(), event.y())

                    # Snap gizmo to selected object
                    if self.gizmo:
                        for obj in self.objects:
                            if obj.id == object_id:
                                self.gizmo.snap_to_object(obj)
                                break

                self.update()
                return  # Don't start camera rotation
            else:
                # Clicked on empty space
                if not shift_held:
                    self.selection_manager.clear()
                    self.selected_id = None
                    # Return gizmo to global mode
                    if self.gizmo:
                        self.gizmo.set_global_mode()
                    self.update()

        # Start camera rotation (only if not moving object)
        self.dragging = True

    def mouseMoveEvent(self, event):
        """Handle mouse drag for camera rotation, pan, and object movement."""
        # Axis gizmo drag overrides everything else
        if self.gizmo and self.gizmo.dragging and (event.buttons() & Qt.LeftButton):
            self.gizmo.on_mouse_drag(event.x(), event.y())
            return

        # Handle object movement (click-and-drag)
        if self.moving_object and (event.buttons() & Qt.LeftButton):
            if self.gizmo and self.gizmo.dragging:
                return  # Do not free-drag when axis gizmo is active
            self.move_selected_objects(event.x(), event.y())
            return

        if not self.dragging or self.last_mouse_pos is None:
            return

        dx = event.x() - self.last_mouse_pos.x()
        dy = event.y() - self.last_mouse_pos.y()

        # Smooth rotation with mouse drag
        self.rot_y += dx * 0.5  # Horizontal drag rotates around Y axis
        self.rot_x += dy * 0.5  # Vertical drag rotates around X axis

        self.rot_x = max(-89, min(89, self.rot_x))  # Clamp to avoid gimbal lock

        self.last_mouse_pos = event.pos()
        self.update()

    def mouseReleaseEvent(self, event):
        """Handle mouse release."""
        # Release axis gizmo drag
        if self.gizmo:
            self.gizmo.on_mouse_release()

        if event.button() == Qt.LeftButton:
            if self.moving_object:
                self.moving_object = False
                self.drag_start_world_pos = None

        self.dragging = False

    def wheelEvent(self, event):
        """Handle mouse wheel and trackpad scroll for zoom."""
        # Try both angleDelta and pixelDelta for better trackpad support
        delta_y = event.angleDelta().y()
        pixel_delta = event.pixelDelta().y()

        # Use pixel delta if available (trackpad), otherwise angle delta (mouse wheel)
        delta = pixel_delta if pixel_delta != 0 else delta_y

        if delta != 0:
            # Smooth zoom
            if delta > 0:
                self.distance *= 0.9  # Zoom in
            else:
                self.distance *= 1.1  # Zoom out

            # Prevent getting too close (grid clipping) or too far
            self.distance = max(2.0, min(100.0, self.distance))
            self.update()

    def set_camera_view(self, view_name):
        """
        Set camera to a predefined orthogonal view.

        Args:
            view_name: "front", "left", "right", or "top"
        """
        print(f"[SimpleGridWidget] Setting camera to {view_name} view")

        if view_name == "front":
            # Looking at front face (along +Z axis)
            self.rot_x = 0.0
            self.rot_y = 0.0
        elif view_name == "left":
            # Looking from left side (along +X axis)
            self.rot_x = 0.0
            self.rot_y = 90.0
        elif view_name == "right":
            # Looking from right side (along -X axis)
            self.rot_x = 0.0
            self.rot_y = -90.0
        elif view_name == "top":
            # Looking down from above (along -Y axis)
            self.rot_x = 89.0  # Almost straight down (avoid gimbal lock at exactly 90)
            self.rot_y = 0.0

        # Trigger redraw
        self.update()

    def contextMenuEvent(self, event):
        """
        Handle right-click context menu.
        This automatically handles both:
          - Right mouse button click
          - Two-finger trackpad click on macOS
        """
        print(f"[SimpleGridWidget] Context menu requested at ({event.x()}, {event.y()})")

        # Find which object was clicked
        objects_dict = {obj.id: obj for obj in self.objects}
        object_id = self.raycaster.pick(event.x(), event.y(), objects_dict)

        if object_id is None:
            print("[SimpleGridWidget] No object under cursor - no context menu")
            return

        # Find the object
        clicked_object = None
        for obj in self.objects:
            if obj.id == object_id:
                clicked_object = obj
                break

        if not clicked_object:
            return

        print(f"[SimpleGridWidget] Showing context menu for object {object_id}")

        # Create context menu (new signature: just takes obj)
        menu = ObjectContextMenu(obj=clicked_object, parent=self)

        # Connect signals
        menu.save_part_requested.connect(lambda data: self._handle_save_part(data, clicked_object))
        menu.delete_requested.connect(lambda: self._handle_delete(clicked_object.id))

        # Show menu at cursor position
        menu.exec_(event.globalPos())

    def _handle_save_part(self, data, obj):
        """Handle saving a part from context menu."""
        print(f"[SimpleGridWidget] Saving part: {data['part_name']} for preset: {data['preset_name']}")

        # Use PresetSaver to save the part
        saver = PresetSaver()
        result = saver.save_preset_part(
            mesh_data=data["mesh"],
            part_name=data["part_name"],
            preset_name=data["preset_name"]
        )

        print(f"[SimpleGridWidget] Part saved:")
        print(f"  - Preset file: {result['preset_file']}")
        print(f"  - Mesh file: {result['mesh_file']}")
        print(f"  - Icon file: {result['icon_file']}")

        # Notify preset creator panel to add the part
        if self.preset_creator_panel:
            self.preset_creator_panel.notify_part_saved(
                part_name=data["part_name"],
                preset_name=data["preset_name"],
                icon_file=result["icon_file"],
                preset_file=result["preset_file"]
            )

    def _handle_add_to_preset(self, obj):
        """Handle adding an object to the preset creator."""
        print(f"[SimpleGridWidget] Add to preset requested for object {obj.id}")

        # Notify preset creator panel to add unsaved part
        if self.preset_creator_panel:
            self.preset_creator_panel.add_unsaved_part(obj)
            print(f"[SimpleGridWidget] Added object {obj.id} to preset creator panel")
        else:
            print("[SimpleGridWidget] Warning: No preset creator panel connected")

    def _handle_delete(self, obj_id):
        """Handle deleting an object."""
        print(f"[SimpleGridWidget] Delete requested for object {obj_id}")
        # First select the object, then delete it immediately
        self.selection_manager.select(obj_id)
        self.delete_objects([obj_id])

    def copy_selected_object(self):
        """Copy the currently selected object to clipboard."""
        selected_id = self.selection_manager.get_selected()
        if not selected_id:
            print("[SimpleGridWidget] No object selected to copy")
            return

        # Find the selected object
        for obj in self.objects:
            if obj.id == selected_id:
                # Store a copy of the object data
                self.clipboard = {
                    'type': obj.type,
                    'position': obj.position.copy(),
                    'rotation': obj.rotation.copy(),
                    'scale': obj.scale.copy(),
                    'vertices': obj.vertices.copy() if hasattr(obj, 'vertices') else None,
                    'indices': obj.indices.copy() if hasattr(obj, 'indices') else None,
                    'normals': obj.normals.copy() if hasattr(obj, 'normals') and obj.normals is not None else None
                }
                print(f"[SimpleGridWidget] Copied {obj.type} object")
                return

    def paste_object(self):
        """Paste the object from clipboard."""
        if not self.clipboard:
            print("[SimpleGridWidget] Clipboard is empty")
            return

        # Save state before pasting
        self.save_state()

        # Create new object from clipboard data
        new_obj = SimpleObject(
            obj_id=self.next_id,
            obj_type=self.clipboard['type'],
            position=self.clipboard['position'].copy(),
            vertices=self.clipboard['vertices'].copy() if self.clipboard['vertices'] is not None else None,
            indices=self.clipboard['indices'].copy() if self.clipboard['indices'] is not None else None,
            normals=self.clipboard['normals'].copy() if self.clipboard['normals'] is not None else None
        )

        # Copy rotation and scale
        new_obj.rotation = self.clipboard['rotation'].copy()
        new_obj.scale = self.clipboard['scale'].copy()

        # Offset position slightly so it's visible next to original
        new_obj.position[0] += 2.0  # Offset by 2 units on X axis

        # Add to objects list
        self.objects.append(new_obj)
        self.next_id += 1

        # Select the new object
        self.selection_manager.select(new_obj.id)

        print(f"[SimpleGridWidget] Pasted {new_obj.type} object")
        self.update()

    # ===============================================================
    # UNDO/REDO SYSTEM
    # ===============================================================

    def save_state(self):
        """Save current state to undo stack."""
        # Create deep copy of current state
        state = {
            'objects': [],
            'next_id': self.next_id,
            'selected_ids': set(self.selection_manager.get_all_selected())
        }

        # Deep copy each object
        for obj in self.objects:
            obj_copy = {
                'id': obj.id,
                'type': obj.type,
                'position': obj.position.copy(),
                'rotation': obj.rotation.copy(),
                'scale': obj.scale.copy(),
                'vertices': obj.vertices.copy() if hasattr(obj, 'vertices') and obj.vertices is not None else None,
                'indices': obj.indices.copy() if hasattr(obj, 'indices') and obj.indices is not None else None,
                'normals': obj.normals.copy() if hasattr(obj, 'normals') and obj.normals is not None else None
            }
            state['objects'].append(obj_copy)

        # Add to undo stack
        self.undo_stack.append(state)

        # Limit stack size
        if len(self.undo_stack) > self.max_undo_history:
            self.undo_stack.pop(0)

        # Clear redo stack when new action is performed
        self.redo_stack.clear()

    def undo(self):
        """Undo last action."""
        if not self.undo_stack:
            print("[SimpleGridWidget] Nothing to undo")
            return

        # Save current state to redo stack
        current_state = {
            'objects': [],
            'next_id': self.next_id,
            'selected_ids': set(self.selection_manager.get_all_selected())
        }

        for obj in self.objects:
            obj_copy = {
                'id': obj.id,
                'type': obj.type,
                'position': obj.position.copy(),
                'rotation': obj.rotation.copy(),
                'scale': obj.scale.copy(),
                'vertices': obj.vertices.copy() if hasattr(obj, 'vertices') and obj.vertices is not None else None,
                'indices': obj.indices.copy() if hasattr(obj, 'indices') and obj.indices is not None else None,
                'normals': obj.normals.copy() if hasattr(obj, 'normals') and obj.normals is not None else None
            }
            current_state['objects'].append(obj_copy)

        self.redo_stack.append(current_state)

        # Restore previous state
        previous_state = self.undo_stack.pop()
        self._restore_state(previous_state)

        print("[SimpleGridWidget] Undo performed")

    def redo(self):
        """Redo last undone action."""
        if not self.redo_stack:
            print("[SimpleGridWidget] Nothing to redo")
            return

        # Save current state to undo stack
        current_state = {
            'objects': [],
            'next_id': self.next_id,
            'selected_ids': set(self.selection_manager.get_all_selected())
        }

        for obj in self.objects:
            obj_copy = {
                'id': obj.id,
                'type': obj.type,
                'position': obj.position.copy(),
                'rotation': obj.rotation.copy(),
                'scale': obj.scale.copy(),
                'vertices': obj.vertices.copy() if hasattr(obj, 'vertices') and obj.vertices is not None else None,
                'indices': obj.indices.copy() if hasattr(obj, 'indices') and obj.indices is not None else None,
                'normals': obj.normals.copy() if hasattr(obj, 'normals') and obj.normals is not None else None
            }
            current_state['objects'].append(obj_copy)

        self.undo_stack.append(current_state)

        # Restore redo state
        redo_state = self.redo_stack.pop()
        self._restore_state(redo_state)

        print("[SimpleGridWidget] Redo performed")

    def _restore_state(self, state):
        """Restore objects to a saved state."""
        # Clear current objects
        self.objects.clear()

        # Restore objects from state
        for obj_data in state['objects']:
            obj = SimpleObject(
                obj_id=obj_data['id'],
                obj_type=obj_data['type'],
                position=obj_data['position'].copy(),
                vertices=obj_data['vertices'].copy() if obj_data['vertices'] is not None else None,
                indices=obj_data['indices'].copy() if obj_data['indices'] is not None else None,
                normals=obj_data['normals'].copy() if obj_data['normals'] is not None else None
            )
            obj.rotation = obj_data['rotation'].copy()
            obj.scale = obj_data['scale'].copy()
            self.objects.append(obj)

        # Restore next_id
        self.next_id = state['next_id']

        # Restore selection
        self.selection_manager.clear_selection()
        for obj_id in state['selected_ids']:
            self.selection_manager.select(obj_id)

        self.update()

    def keyPressEvent(self, event):
        """Handle keyboard input."""
        step = 2.0  # Smoother movement with smaller steps
        move_step = 0.5  # Object movement step size

        # Delete/Backspace for object deletion
        if event.key() in (Qt.Key_Delete, Qt.Key_Backspace):
            self.delete_selected_objects()
            return

        # Ctrl+C to copy
        if event.key() == Qt.Key_C and (event.modifiers() & Qt.ControlModifier):
            self.copy_selected_object()
            return

        # Ctrl+V to paste
        if event.key() == Qt.Key_V and (event.modifiers() & Qt.ControlModifier):
            self.paste_object()
            return

        # Ctrl+A to select all
        if event.key() == Qt.Key_A and (event.modifiers() & Qt.ControlModifier):
            all_ids = [obj.id for obj in self.objects]
            self.selection_manager.select_all(all_ids)
            self.update()
            return

        # Cmd+Z to undo (Ctrl on Mac is actually Cmd)
        if event.key() == Qt.Key_Z and (event.modifiers() & Qt.ControlModifier):
            if event.modifiers() & Qt.ShiftModifier:
                # Cmd+Shift+Z to redo
                self.redo()
            else:
                # Cmd+Z to undo
                self.undo()
            return

        # Arrow keys - move objects if selected, otherwise rotate camera
        selected_ids = self.selection_manager.get_all_selected()

        if event.key() in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
            if selected_ids:
                # Save state before moving objects
                self.save_state()

                # Move selected objects relative to camera view
                # Get camera's forward and right vectors on the ground plane
                ry = np.radians(self.rot_y)

                # Camera's forward direction (projected onto XZ plane)
                forward_x = -np.sin(ry)
                forward_z = -np.cos(ry)

                # Camera's right direction
                right_x = np.cos(ry)
                right_z = -np.sin(ry)

                # Calculate movement based on key
                dx, dz = 0.0, 0.0
                if event.key() == Qt.Key_Left:
                    dx = -right_x * move_step
                    dz = -right_z * move_step
                elif event.key() == Qt.Key_Right:
                    dx = right_x * move_step
                    dz = right_z * move_step
                elif event.key() == Qt.Key_Up:
                    dx = forward_x * move_step
                    dz = forward_z * move_step
                elif event.key() == Qt.Key_Down:
                    dx = -forward_x * move_step
                    dz = -forward_z * move_step

                # Apply movement to all selected objects
                for obj_id in selected_ids:
                    for obj in self.objects:
                        if obj.id == obj_id:
                            obj.position[0] += dx
                            obj.position[2] += dz
                            break

                # Update gizmo position
                if self.gizmo and self.gizmo.mode == "snapped" and selected_ids:
                    for obj in self.objects:
                        if obj.id in selected_ids:
                            self.gizmo.gizmo_world_pos = obj.position.copy()
                            break

                self.update()
                return
            else:
                # No selection - rotate camera
                if event.key() == Qt.Key_Left:
                    self.rot_y -= step
                elif event.key() == Qt.Key_Right:
                    self.rot_y += step
                elif event.key() == Qt.Key_Up:
                    self.rot_x -= step
                elif event.key() == Qt.Key_Down:
                    self.rot_x += step

        # WASD for panning
        elif event.key() == Qt.Key_W:
            self.pan_y -= 0.2
        elif event.key() == Qt.Key_S:
            self.pan_y += 0.2
        elif event.key() == Qt.Key_A:
            self.pan_x += 0.2
        elif event.key() == Qt.Key_D:
            self.pan_x -= 0.2

        # Q/E for zoom
        elif event.key() == Qt.Key_Q:
            self.distance *= 1.1
            self.distance = max(2.0, min(100.0, self.distance))
        elif event.key() == Qt.Key_E:
            self.distance *= 0.9
            self.distance = max(2.0, min(100.0, self.distance))

        # R to reset
        elif event.key() == Qt.Key_R:
            self.rot_x = 45.0
            self.rot_y = 45.0
            self.distance = 15.0
            self.pan_x = 0.0
            self.pan_y = 0.0

        self.update()

    # ================================================================
    #                           OBJECT DELETION
    # ================================================================

    def delete_selected_objects(self):
        """Delete all selected objects."""
        selected_ids = self.selection_manager.get_all_selected()
        if not selected_ids:
            print("[SimpleGridWidget] Delete ignored — no selection.")
            return

        # Save state before deleting
        self.save_state()

        # Remove objects from the list
        deleted_count = 0
        for obj_id in selected_ids:
            for i, obj in enumerate(self.objects):
                if obj.id == obj_id:
                    self.objects.pop(i)
                    deleted_count += 1
                    print(f"[SimpleGridWidget] Deleted object id={obj_id}")
                    break

        # Clear selection
        self.selection_manager.clear()
        self.selected_id = None

        # Reset gizmo to center (global mode)
        if self.gizmo:
            self.gizmo.set_global_mode()

        print(f"[SimpleGridWidget] Deleted {deleted_count} objects.")
        self.update()

    # ================================================================
    #                           OBJECT MOVEMENT
    # ================================================================

    def move_selected_objects(self, x, y):
        """Move all selected objects based on mouse position in world space."""
        selected_ids = self.selection_manager.get_all_selected()
        if not selected_ids:
            return

        # Get current mouse position in world space
        current_world_pos = self._screen_to_world_ground(x, y)
        if current_world_pos is None:
            return

        if self.drag_start_world_pos is None:
            self.drag_start_world_pos = current_world_pos
            return

        # Calculate world-space delta
        delta_x = current_world_pos[0] - self.drag_start_world_pos[0]
        delta_z = current_world_pos[2] - self.drag_start_world_pos[2]

        # Move all selected objects by the delta
        for obj_id in selected_ids:
            for obj in self.objects:
                if obj.id == obj_id:
                    obj.position[0] += delta_x
                    obj.position[2] += delta_z
                    break

        # Update drag start position for next frame
        self.drag_start_world_pos = current_world_pos

        # Update snapped gizmo world position
        if self.gizmo and self.gizmo.mode == "snapped":
            sel = self.selection_manager.get_all_selected()
            if sel:
                for obj in self.objects:
                    if obj.id in sel:
                        self.gizmo.gizmo_world_pos = obj.position.copy()
                        break

        self.update()
