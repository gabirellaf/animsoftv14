from PyQt5.QtCore import Qt


class InputRouter:
    """
    Routes ALL mouse and keyboard input for the Character Window.

    Core responsibilities:
        - Decide whether input affects:
            * camera
            * modeling tools
            * sculpting tools
            * rigging tools
            * axis movement
            * selection
        - Prevent mode conflicts
        - Maintain a smooth user experience

    This file will expand over time as more tools are added.
    """

    def __init__(self, event_bus, state_manager, mode_manager):
        self.event_bus = event_bus
        self.state_manager = state_manager
        self.mode_manager = mode_manager

        # Track mouse states
        self.mouse_down = False
        self.mouse_button = None
        self.last_mouse_pos = None

        # Camera movement flags
        self.is_orbiting = False
        self.is_panning = False

    # ======================================================================
    #                           MOUSE EVENTS
    # ======================================================================

    def on_mouse_press(self, event):
        self.mouse_down = True
        self.mouse_button = event.button()
        self.last_mouse_pos = event.pos()

        # -------------------- AXIS SELECTION (placeholder) --------------------
        # Later: check if user clicked an axis handle
        self.state_manager.set_value("mouse_down", True)

        # Left click = select object or select axis
        if event.button() == Qt.LeftButton:
            # For now, just publish selection event
            self.event_bus.publish("viewport_left_click", event.pos())

        # Right click = camera orbit
        if event.button() == Qt.RightButton:
            self.is_orbiting = True

        # Middle click = camera pan
        if event.button() == Qt.MiddleButton:
            self.is_panning = True

    # ----------------------------------------------------------------------

    def on_mouse_move(self, event):
        if not self.mouse_down:
            return

        dx = event.x() - self.last_mouse_pos.x()
        dy = event.y() - self.last_mouse_pos.y()

        mode = self.mode_manager.get_mode()

        # ---------------------- CAMERA ORBIT -------------------------
        if self.is_orbiting:
            self._orbit_camera(dx, dy)

        # ---------------------- CAMERA PAN ---------------------------
        elif self.is_panning or (self.mouse_button == Qt.RightButton and event.modifiers() & Qt.ShiftModifier):
            self._pan_camera(dx, dy)

        # ---------------------- SCULPT OR MODEL DRAG -----------------
        elif mode in ("model", "sculpt"):
            self._drag_tool(dx, dy)

        self.last_mouse_pos = event.pos()

    # ----------------------------------------------------------------------

    def on_mouse_release(self, event):
        self.mouse_down = False
        self.state_manager.set_value("mouse_down", False)

        self.is_orbiting = False
        self.is_panning = False
        self.mouse_button = None

    # ----------------------------------------------------------------------

    def on_wheel(self, event):
        delta = event.angleDelta().y()
        self._zoom_camera(delta)

    # ======================================================================
    #                             KEYBOARD INPUT
    # ======================================================================

    def on_key_press(self, event):
        mode = self.mode_manager.get_mode()

        key = event.key()
        axis = self.state_manager.get_value("active_axis")

        # ==============================================================
        #            CASE 1: An axis is selected → move object
        # ==============================================================
        if axis:
            self._move_object_on_axis(axis, key)
            return

        # ==============================================================
        #            CASE 2: No axis → move camera with arrows
        # ==============================================================
        if key in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
            self._move_camera_with_arrows(key)
            return

        # ==============================================================
        #            CASE 3: Mode-based shortcuts
        # ==============================================================
        if mode == "model":
            self._modeling_hotkeys(key)

        elif mode == "sculpt":
            self._sculpting_hotkeys(key)

        elif mode == "rigging":
            self._rigging_hotkeys(key)

        elif mode == "expressions":
            self._expression_hotkeys(key)

        elif mode == "animate":
            self._animate_hotkeys(key)

    # ----------------------------------------------------------------------

    def on_key_release(self, event):
        pass  # reserved for future tools

    # ======================================================================
    #                            CAMERA FUNCTIONS
    # ======================================================================

    def _orbit_camera(self, dx, dy):
        """Rotate camera smoothly."""
        cam = self.state_manager.get_value("camera_state")

        # Use default values if camera_state empty
        rot_x = cam.get("rot_x", 32.0)
        rot_y = cam.get("rot_y", 45.0)

        rot_y += dx * 0.4     # horizontal orbit
        rot_x += dy * 0.4     # vertical orbit

        rot_x = max(-89, min(89, rot_x))  # clamp up/down

        self.state_manager.set_value("camera_state", {
            "rot_x": rot_x,
            "rot_y": rot_y,
            "distance": cam.get("distance", 8.0)
        })

        self.event_bus.publish("camera_updated", None)

    # ----------------------------------------------------------------------

    def _pan_camera(self, dx, dy):
        """Pan the camera horizontally/vertically in world space."""
        cam = self.state_manager.get_value("camera_state")

        pan_x = cam.get("pan_x", 0.0) - dx * 0.01
        pan_y = cam.get("pan_y", 0.0) + dy * 0.01

        cam.update({"pan_x": pan_x, "pan_y": pan_y})
        self.state_manager.set_value("camera_state", cam)

        self.event_bus.publish("camera_updated", None)

    # ----------------------------------------------------------------------

    def _zoom_camera(self, delta):
        """Zoom in/out smoothly."""
        cam = self.state_manager.get_value("camera_state")
        dist = cam.get("distance", 8.0)

        dist *= 0.9 if delta > 0 else 1.1
        dist = max(1.0, min(100.0, dist))

        cam.update({"distance": dist})
        self.state_manager.set_value("camera_state", cam)

        self.event_bus.publish("camera_updated", None)

    # ======================================================================
    #                         AXIS MOVEMENT LOGIC
    # ======================================================================

    def _move_object_on_axis(self, axis, key):
        """Move object along the selected axis with arrow keys."""
        selected = self.state_manager.get_value("selected_object")
        if not selected:
            return

        step = 0.1

        if axis == "x":
            if key == Qt.Key_Left:
                selected.position.x -= step
            elif key == Qt.Key_Right:
                selected.position.x += step

        elif axis == "y":  # vertical
            if key == Qt.Key_Up:
                selected.position.y += step
            elif key == Qt.Key_Down:
                selected.position.y -= step

        elif axis == "z":
            if key == Qt.Key_Up:
                selected.position.z += step
            elif key == Qt.Key_Down:
                selected.position.z -= step

        self.event_bus.publish("object_moved", selected)

    # ======================================================================
    #                     CAMERA ARROW MOVEMENT (when no axis)
    # ======================================================================

    def _move_camera_with_arrows(self, key):
        """Arrow keys shift camera when no axis is selected."""
        cam = self.state_manager.get_value("camera_state")
        pan_x = cam.get("pan_x", 0.0)
        pan_y = cam.get("pan_y", 0.0)

        if key == Qt.Key_Left:
            pan_x += 0.1
        elif key == Qt.Key_Right:
            pan_x -= 0.1
        elif key == Qt.Key_Up:
            pan_y -= 0.1
        elif key == Qt.Key_Down:
            pan_y += 0.1

        cam.update({"pan_x": pan_x, "pan_y": pan_y})
        self.state_manager.set_value("camera_state", cam)
        self.event_bus.publish("camera_updated", None)

    # ======================================================================
    #                          TOOL DRAG FUNCTION
    # ======================================================================

    def _drag_tool(self, dx, dy):
        """Handle dragging for modeling or sculpting tools."""
        # Placeholder for future tool implementation
        pass

    # ======================================================================
    #               PLACEHOLDER HOTKEY FUNCTIONS FOR FUTURE TOOLS
    # ======================================================================

    def _modeling_hotkeys(self, key):
        pass

    def _sculpting_hotkeys(self, key):
        pass

    def _rigging_hotkeys(self, key):
        pass

    def _expression_hotkeys(self, key):
        pass

    def _animate_hotkeys(self, key):
        pass

