# CharacterWindow/gizmo/gizmo_manager_pyopengl.py

import numpy as np
from .axis_handle import AxisHandle
from .axis_hitboxes import AxisHitTester
from .axis_renderer_pyopengl import AxisRendererPyOpenGL


class GizmoManagerPyOpenGL:
    """
    Manages the transform gizmo for SimpleGridWidget (PyOpenGL):
        - Global (origin tripod)
        - Snapped (at object origin)
        - Hover detection
        - Axis activation
        - Dragging for constrained movement
    """

    def __init__(self, widget):
        """
        widget = instance of SimpleGridWidget
        """
        self.widget = widget

        # Create handles for X/Y/Z
        self.handles = {
            "x": AxisHandle("x"),
            "y": AxisHandle("y"),
            "z": AxisHandle("z"),
        }

        # Rendering and hit detection systems
        self.renderer = AxisRendererPyOpenGL(self.handles)
        self.hit_tester = AxisHitTester(widget, self.handles)

        # STATE
        self.mode = "global"          # "global" or "snapped"
        self.active_axis = None       # "x" | "y" | "z"
        self.active_transform_type = None  # "translate" | "rotate" | "scale"
        self.dragging = False
        self.drag_start_mouse = None
        self.drag_start_obj_pos = None
        self.drag_start_obj_rotation = None  # For rotation mode
        self.drag_start_obj_scale = None     # For scale mode

        # Gizmo position in world space (when snapped)
        self.gizmo_world_pos = np.array([0, 0, 0], dtype=np.float32)

    # ----------------------------------------------------------------------
    #  MODE SWITCHING
    # ----------------------------------------------------------------------

    def set_global_mode(self):
        """Switch back to global tripod mode."""
        self.mode = "global"
        self.active_axis = None
        self.dragging = False

    def snap_to_object(self, obj):
        """Snap gizmo instantly to object origin."""
        self.mode = "snapped"
        self.gizmo_world_pos = obj.position.copy().astype(np.float32)

        # Update handle positions
        for handle in self.handles.values():
            handle.set_world_position(self.gizmo_world_pos)

    # ----------------------------------------------------------------------
    #  UPDATE / RENDER
    # ----------------------------------------------------------------------

    def draw(self):
        """Draws the gizmo according to its current mode."""
        camera_distance = self.widget.distance

        # Update handle scales
        scale = self.renderer.compute_scale(camera_distance)
        for handle in self.handles.values():
            handle.set_scale(scale)

        if self.mode == "global":
            # Draw the small tripod at origin
            self.renderer.draw_global_tripod(camera_distance)

        elif self.mode == "snapped":
            # Update world position if selected object moves
            sel = self._get_selected_object()
            if sel is not None:
                self.gizmo_world_pos = sel.position.copy().astype(np.float32)
                for handle in self.handles.values():
                    handle.set_world_position(self.gizmo_world_pos)

            # Draw full-axis gizmo at object position
            self.renderer.draw(self.gizmo_world_pos, camera_distance)

    # ----------------------------------------------------------------------
    #  INPUT EVENTS
    # ----------------------------------------------------------------------

    def on_mouse_press(self, x, y):
        """
        Returns True if gizmo wants to capture input.
        Detects which handle was clicked (arrow/circle/cube) to determine transform type.
        """
        if self.mode == "global":
            return False  # cannot interact in global mode

        # Hit test returns (axis, transform_type) or None
        hit_result = self.hit_tester.pick_handle(x, y, self.gizmo_world_pos)

        if hit_result is not None:
            axis, transform_type = hit_result
            self.active_axis = axis
            self.active_transform_type = transform_type
            self.dragging = True
            self.drag_start_mouse = np.array([x, y], dtype=np.float32)

            obj = self._get_selected_object()
            if obj is not None:
                self.drag_start_obj_pos = obj.position.copy()
                # Store initial rotation and scale
                if hasattr(obj, 'rotation'):
                    self.drag_start_obj_rotation = obj.rotation.copy()
                else:
                    self.drag_start_obj_rotation = np.array([0, 0, 0], dtype=np.float32)

                if hasattr(obj, 'scale'):
                    self.drag_start_obj_scale = obj.scale.copy()
                else:
                    self.drag_start_obj_scale = np.array([1, 1, 1], dtype=np.float32)

            self._set_axis_active(axis)
            print(f"[Gizmo] {transform_type.upper()} on {axis.upper()} axis")
            return True

        return False

    def on_mouse_drag(self, x, y):
        """Transform object based on which handle was grabbed."""
        if not self.dragging or self.active_axis is None or self.active_transform_type is None:
            return

        obj = self._get_selected_object()
        if obj is None:
            return

        # Route to appropriate transform handler based on grabbed handle
        if self.active_transform_type == "translate":
            self._handle_translate_drag(obj, x, y)
        elif self.active_transform_type == "rotate":
            self._handle_rotate_drag(obj, x, y)
        elif self.active_transform_type == "scale":
            self._handle_scale_drag(obj, x, y)

        self.widget.update()

    def _handle_translate_drag(self, obj, x, y):
        """Handle translation along active axis."""
        # Mouse delta
        mx, my = float(x), float(y)
        dx = mx - self.drag_start_mouse[0]
        dy = my - self.drag_start_mouse[1]

        # Get the axis direction in world space
        axis_dir = self.handles[self.active_axis].direction_vector()

        # Project axis direction to screen space
        screen_dir = self._project_axis_to_screen(axis_dir)

        # Calculate movement along the axis
        mouse_vec = np.array([dx, dy], dtype=np.float32)

        if np.linalg.norm(screen_dir) > 0.001:
            axis_movement = np.dot(mouse_vec, screen_dir) / np.linalg.norm(screen_dir)
        else:
            axis_movement = 0

        # Convert to world units
        scale = 0.005 * self.widget.distance
        world_movement = axis_movement * scale

        # Apply movement along the axis
        new_pos = self.drag_start_obj_pos.copy()
        new_pos += axis_dir * world_movement

        obj.position = new_pos.astype(np.float32)
        self.gizmo_world_pos = new_pos.astype(np.float32)

    def _handle_rotate_drag(self, obj, x, y):
        """Handle rotation around active axis following mouse direction."""
        # Mouse delta
        mx, my = float(x), float(y)
        dx = mx - self.drag_start_mouse[0]
        dy = my - self.drag_start_mouse[1]

        # Get the screen-space direction perpendicular to the axis
        # For rotation, we want movement perpendicular to the axis
        axis_dirs = {
            "x": np.array([1, 0, 0], dtype=np.float32),
            "y": np.array([0, 1, 0], dtype=np.float32),
            "z": np.array([0, 0, 1], dtype=np.float32)
        }

        axis_dir = axis_dirs[self.active_axis]
        screen_axis = self._project_axis_to_screen(axis_dir)

        # Calculate perpendicular direction for rotation
        # Rotate screen axis 90 degrees
        perp_dir = np.array([-screen_axis[1], screen_axis[0]], dtype=np.float32)

        # Mouse movement vector
        mouse_vec = np.array([dx, -dy], dtype=np.float32)  # -dy because screen Y is inverted

        # Project mouse movement onto perpendicular direction
        if np.linalg.norm(perp_dir) > 0.001:
            perp_dir = perp_dir / np.linalg.norm(perp_dir)
            rotation_delta = np.dot(mouse_vec, perp_dir) * 0.5  # Rotation sensitivity
        else:
            rotation_delta = (dx - dy) * 0.5  # Fallback

        # Ensure object has rotation attribute
        if not hasattr(obj, 'rotation'):
            obj.rotation = np.array([0, 0, 0], dtype=np.float32)

        # Apply rotation to the appropriate axis
        new_rotation = self.drag_start_obj_rotation.copy()

        axis_idx = {"x": 0, "y": 1, "z": 2}[self.active_axis]
        new_rotation[axis_idx] += rotation_delta

        obj.rotation = new_rotation.astype(np.float32)

    def _handle_scale_drag(self, obj, x, y):
        """Handle scaling along active axis following mouse direction."""
        # Mouse delta
        mx, my = float(x), float(y)
        dx = mx - self.drag_start_mouse[0]
        dy = my - self.drag_start_mouse[1]

        # Get the screen-space direction of the axis
        axis_dirs = {
            "x": np.array([1, 0, 0], dtype=np.float32),
            "y": np.array([0, 1, 0], dtype=np.float32),
            "z": np.array([0, 0, 1], dtype=np.float32)
        }

        axis_dir = axis_dirs[self.active_axis]
        screen_axis = self._project_axis_to_screen(axis_dir)

        # Mouse movement vector
        mouse_vec = np.array([dx, -dy], dtype=np.float32)  # -dy because screen Y is inverted

        # Project mouse movement onto axis direction
        if np.linalg.norm(screen_axis) > 0.001:
            screen_axis_norm = screen_axis / np.linalg.norm(screen_axis)
            scale_delta = np.dot(mouse_vec, screen_axis_norm) * 0.01  # Scale sensitivity
        else:
            scale_delta = (dx + dy) * 0.01  # Fallback

        # Ensure object has scale attribute
        if not hasattr(obj, 'scale'):
            obj.scale = np.array([1, 1, 1], dtype=np.float32)

        # Apply scale to the appropriate axis
        new_scale = self.drag_start_obj_scale.copy()

        axis_idx = {"x": 0, "y": 1, "z": 2}[self.active_axis]
        new_scale[axis_idx] = max(0.1, self.drag_start_obj_scale[axis_idx] + scale_delta)

        obj.scale = new_scale.astype(np.float32)

    def on_mouse_release(self):
        """Stop dragging."""
        self.dragging = False
        self.active_axis = None
        self._reset_all_handle_states()

    # ----------------------------------------------------------------------
    #  HANDLE STATE HELPERS
    # ----------------------------------------------------------------------

    def _set_axis_active(self, axis):
        """Mark one axis active, reset others."""
        for name, handle in self.handles.items():
            handle.active = (name == axis)
            handle.hover = False

    def _reset_all_handle_states(self):
        for h in self.handles.values():
            h.active = False
            h.hover = False

    # ----------------------------------------------------------------------
    #  PROJECTION HELPERS
    # ----------------------------------------------------------------------

    def _project_axis_to_screen(self, axis_dir):
        """
        Project a world-space axis direction to screen space.
        Returns a 2D vector showing how the axis appears on screen.
        """
        # Get the object position (gizmo origin)
        origin = self.gizmo_world_pos

        # Get projection and view matrices
        proj = self.widget._projection_matrix()
        view = self.widget._view_matrix()
        pv = proj @ view

        # Project origin and origin + axis to screen
        def to_screen(world_pos):
            p = np.append(world_pos, 1.0)
            clip = pv @ p
            if abs(clip[3]) < 0.001:
                return np.array([0, 0], dtype=np.float32)
            ndc = clip[:2] / clip[3]
            # Convert to screen pixels
            screen_x = (ndc[0] + 1) * 0.5 * self.widget.width()
            screen_y = (1 - ndc[1]) * 0.5 * self.widget.height()
            return np.array([screen_x, screen_y], dtype=np.float32)

        screen_origin = to_screen(origin)
        screen_end = to_screen(origin + axis_dir)

        # Direction on screen
        screen_dir = screen_end - screen_origin

        # Normalize but keep magnitude info
        length = np.linalg.norm(screen_dir)
        if length > 0.001:
            return screen_dir / length
        return np.array([0, 0], dtype=np.float32)

    # ----------------------------------------------------------------------
    #  SELECTION HELPERS
    # ----------------------------------------------------------------------

    def _get_selected_object(self):
        """Return selected object or None."""
        ids = self.widget.selection_manager.get_all_selected()
        if not ids:
            return None

        # SimpleGridWidget uses self.objects list
        for obj in self.widget.objects:
            if obj.id in ids:
                return obj
        return None
