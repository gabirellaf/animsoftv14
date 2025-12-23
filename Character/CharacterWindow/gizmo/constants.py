# CharacterWindow/gizmo/constants.py

import numpy as np

# --------------------------------------------------------------
#  COLOR CONSTANTS
# --------------------------------------------------------------

AXIS_COLORS = {
    "x": np.array([1.0, 0.25, 0.25], dtype=np.float32),   # red
    "y": np.array([0.3, 1.0, 0.35], dtype=np.float32),    # green (up/down)
    "z": np.array([0.3, 0.6, 1.0], dtype=np.float32),     # blue (front/back)
}

# Hover highlight color
HOVER_COLOR = np.array([1.0, 1.0, 1.0], dtype=np.float32)

# Active drag highlight color
ACTIVE_COLOR = np.array([1.0, 0.85, 0.6], dtype=np.float32)


# --------------------------------------------------------------
#  GEOMETRY CONSTANTS
# --------------------------------------------------------------

# Length of the axis line (in world units)
AXIS_LINE_LENGTH = 1.5

# Arrowhead dimensions (world units)
ARROW_HEAD_LENGTH = 0.28
ARROW_HEAD_RADIUS = 0.06

# Thickness multiplier for line rendering
AXIS_LINE_THICKNESS = 0.04


# --------------------------------------------------------------
#  GIZMO SCALING CONSTANTS
# --------------------------------------------------------------

# The gizmo ALWAYS appears the same size on screen.
# This controls the on-screen scale relative to camera distance.
GIZMO_SCREEN_SCALING = 0.08   # control gizmo size

# Minimum and maximum scaling clamps
GIZMO_MIN_SCALE = 0.7
GIZMO_MAX_SCALE = 2.5


# --------------------------------------------------------------
#  GLOBAL GIZMO POSITION (bottom-left of screen)
# --------------------------------------------------------------

# Offset from bottom-left (in normalized device coords)
GLOBAL_GIZMO_SCREEN_OFFSET = np.array([ -0.85, -0.80 ], dtype=np.float32)

# Scale factor for the tripod gizmo (smaller than the snapped gizmo)
GLOBAL_GIZMO_SCALE = 0.6

