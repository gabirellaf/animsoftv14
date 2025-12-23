# CharacterWindow/gizmo/axis_handle.py

import numpy as np
from .constants import AXIS_COLORS, HOVER_COLOR, ACTIVE_COLOR


class AxisHandle:
    """
    Represents a single axis of the transform gizmo (X, Y, or Z).
    Stores:
        - axis direction
        - colors
        - highlight state
        - active state
        - world-space position (origin)
        - screen/world scale factor (updated each frame)
    """

    def __init__(self, axis_name: str):
        self.axis = axis_name.lower()            # "x" | "y" | "z"
        self.color = AXIS_COLORS[self.axis]      # base color
        self.hover = False                       # mouse hover state
        self.active = False                      # actively dragging
        self.world_pos = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.scale = 1.0                         # updated by gizmo manager

    # --------------------------------------------------------------
    #  Direction vectors (normalized)
    # --------------------------------------------------------------

    def direction_vector(self) -> np.ndarray:
        if self.axis == "x":
            return np.array([1.0, 0.0, 0.0], dtype=np.float32)
        if self.axis == "y":
            return np.array([0.0, 1.0, 0.0], dtype=np.float32)
        if self.axis == "z":
            return np.array([0.0, 0.0, 1.0], dtype=np.float32)

        return np.zeros(3, dtype=np.float32)

    # --------------------------------------------------------------
    #  Color resolution logic
    # --------------------------------------------------------------

    def get_current_color(self) -> np.ndarray:
        """
        Returns the appropriate color depending on:
            - active (dragging)
            - hovered
            - default axis color
        """
        if self.active:
            return ACTIVE_COLOR
        if self.hover:
            return HOVER_COLOR
        return self.color

    # --------------------------------------------------------------
    #  State control
    # --------------------------------------------------------------

    def set_world_position(self, pos: np.ndarray):
        """Set the world-space pivot position."""
        self.world_pos = pos.astype(np.float32)

    def set_scale(self, value: float):
        """Update scale factor for rendering."""
        self.scale = float(value)

    def reset_state(self):
        self.hover = False
        self.active = False

