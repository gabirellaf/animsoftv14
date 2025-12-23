# CharacterWindow/gizmo/gizmo_manager.py

import numpy as np
from .axis_handle import AxisHandle
from .axis_hitboxes import AxisHitTester
from .axis_renderer import AxisRenderer
from .constants import GLOBAL_GIZMO_SCREEN_OFFSET


class GizmoManager:
    """
    Manages the transform gizmo:
        - Global (bottom-left tripod)
        - Snapped (at object origin)
        - Hover detection
        - Axis activation
        - Dragging for constrained movement
    """

    def __init__(self, widget):
        """
        widget = instance of GridWidget
        """
        self.widget = widget
        self.ctx = widget.ctx

        # Create handles for X/Y/Z
        self.handles = {
            "x": AxisHandle("x"),
            "y": AxisHandle("y"),
            "z": AxisHandle("z"),
        }

        # Rendering and hit detection systems
        self.renderer = AxisRenderer(self.ctx, self.handles)
        self.hit_tester = AxisHitTester(widget, self.handles)

        # STATE
        self.mode = "global"          # "global" or "snapped"
        self.active_axis = None       # "x" | "y" | "z"
        self.dragging = False
        self.drag_start_mouse = None
        self.drag_start_obj_pos = None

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
        self.gizmo_world_pos = obj.position.astype(np.float32)

    # ----------------------------------------------------------------------
    #  UPDATE / RENDER
    # ----------------------------------------------------------------------

    def update(self, proj, view):
        """Draws the gizmo according to its current mode."""
        camera_distance = self.widget.distance

        if self.mode == "global":
            # Draw the small tripod in the corner
            self.renderer.draw_global_tripod(proj, view, camera_distance)

        elif self.mode == "snapped":
            # Update world position if selected object moves
            sel = self._get_selected_object()
            if sel is not None:
                self.gizmo_world_pos = sel.position.astype(np.float32)

            # Draw full-axis gizmo at world-space origin
            self.renderer.draw(
                proj,
                view,
                self.gizmo_world_pos,
                camera_distance,
            )

    # ----------------------------------------------------------------------
    #  INPUT EVENTS
    # ----------------------------------------------------------------------

    def on_mouse_press(self, x, y):
        """
        Returns True if gizmo wants to capture input
        (to block camera rotation and free drag).
        """
        if self.mode == "global":
            return False  # cannot interact in global mode

        hit = self.hit_tester.pick_axis(x, y)
        if hit is not None:
            self.active_axis = hit
            self.dragging = True
            self.drag_start_mouse = np.array([x, y], dtype=np.float32)

            obj = self._get_selected_object()
            if obj is not None:
                self.drag_start_obj_pos = obj.position.copy()

            self._set_axis_active(hit)
            return True

        return False

    def on_mouse_drag(self, x, y):
        """Move object only along active axis."""
        if not self.dragging or self.active_axis is None:
            return

        obj = self._get_selected_object()
        if obj is None:
            return

        # Mouse delta
        mx, my = float(x), float(y)
        dx = mx - self.drag_start_mouse[0]
        dy = my - self.drag_start_mouse[1]

        # Convert to world units
        scale = 0.01 * self.widget.distance  # smooth scaling
        mouse_delta_1d = (dx - dy) * scale

        # Apply movement depending on active axis
        new_pos = self.drag_start_obj_pos.copy()

        if self.active_axis == "x":
            new_pos[0] += mouse_delta_1d
        elif self.active_axis == "y":
            new_pos[1] += mouse_delta_1d
        elif self.active_axis == "z":
            new_pos[2] += mouse_delta_1d

        obj.position = new_pos.astype(np.float32)
        self.widget.update()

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
    #  SELECTION HELPERS
    # ----------------------------------------------------------------------

    def _get_selected_object(self):
        """Return selected object or None."""
        ids = self.widget.selection_manager.get_all_selected()
        if not ids:
            return None
        return self.widget.object_manager.get(ids[0])

