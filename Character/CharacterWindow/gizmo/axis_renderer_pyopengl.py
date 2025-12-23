# CharacterWindow/gizmo/axis_renderer_pyopengl.py

import numpy as np
from OpenGL.GL import *
from OpenGL.GLU import *

from .constants import (
    AXIS_COLORS,
    HOVER_COLOR,
    ACTIVE_COLOR,
    AXIS_LINE_LENGTH,
    ARROW_HEAD_LENGTH,
    ARROW_HEAD_RADIUS,
    AXIS_LINE_THICKNESS,
    GIZMO_SCREEN_SCALING,
    GIZMO_MIN_SCALE,
    GIZMO_MAX_SCALE,
    GLOBAL_GIZMO_SCREEN_OFFSET,
    GLOBAL_GIZMO_SCALE,
)


class AxisRendererPyOpenGL:
    """
    Handles all rendering of the transform gizmo (axis lines + arrows).
    Uses PyOpenGL fixed-function pipeline (compatible with SimpleGridWidget).
    """

    def __init__(self, handles):
        self.handles = handles  # dict: {"x": AxisHandle, ...}

    # ----------------------------------------------------------------------
    #  SCREEN-SPACE SCALING
    # ----------------------------------------------------------------------

    def compute_scale(self, camera_distance):
        """
        Scale the gizmo so it stays the same on-screen size.
        """
        scale = camera_distance * GIZMO_SCREEN_SCALING
        return np.clip(scale, GIZMO_MIN_SCALE, GIZMO_MAX_SCALE)

    # ----------------------------------------------------------------------
    #  DRAWING ROUTINE
    # ----------------------------------------------------------------------

    def draw(self, world_origin, camera_distance):
        """
        Draws the combined gizmo at object origin.
        Shows all three transform types simultaneously:
        - Translation arrows
        - Rotation circles
        - Scale cubes
        """
        scale = self.compute_scale(camera_distance)

        glPushMatrix()
        glTranslatef(world_origin[0], world_origin[1], world_origin[2])

        # Draw all three types of handles for each axis
        for axis_name, handle in self.handles.items():
            color = handle.get_current_color()
            direction = handle.direction_vector()

            # 1. Translation: arrow at the end
            self._draw_axis_line(direction, color, scale)
            self._draw_arrow_head(direction, color, scale)

            # 2. Rotation: circle perpendicular to axis
            self._draw_rotation_circle(direction, color, scale)

            # 3. Scale: cube at the end (slightly offset from arrow)
            self._draw_scale_cube(direction, color, scale)

        glPopMatrix()

    # ----------------------------------------------------------------------
    #  BOTTOM-LEFT GLOBAL TRIPOD
    # ----------------------------------------------------------------------

    def draw_global_tripod(self, camera_distance):
        """
        Draw the small tripod at the origin (global mode).
        """
        scale = GLOBAL_GIZMO_SCALE * self.compute_scale(camera_distance)

        glPushMatrix()
        # Draw at origin
        glTranslatef(0, 0, 0)

        # Draw each axis
        for axis_name, handle in self.handles.items():
            color = AXIS_COLORS[axis_name]  # Always use base color for global
            direction = handle.direction_vector()

            self._draw_axis_line(direction, color, scale)
            self._draw_arrow_head(direction, color, scale)

        glPopMatrix()

    # ----------------------------------------------------------------------
    #  AXIS LINE DRAWING
    # ----------------------------------------------------------------------

    def _draw_axis_line(self, direction, color, scale):
        """Draw a single axis line."""
        glLineWidth(3.0)
        glBegin(GL_LINES)
        glColor3f(color[0], color[1], color[2])

        # Start at origin
        glVertex3f(0, 0, 0)

        # End at scaled length
        end = direction * AXIS_LINE_LENGTH * scale
        glVertex3f(end[0], end[1], end[2])

        glEnd()
        glLineWidth(1.0)

    # ----------------------------------------------------------------------
    #  ARROW HEAD DRAWING
    # ----------------------------------------------------------------------

    def _draw_arrow_head(self, direction, color, scale):
        """Draw an arrow head (cone) at the end of the axis."""
        glColor3f(color[0], color[1], color[2])

        # Arrow base position
        base_pos = direction * AXIS_LINE_LENGTH * scale

        # Arrow tip position
        tip_pos = direction * (AXIS_LINE_LENGTH + ARROW_HEAD_LENGTH) * scale

        # Draw cone using triangle fan
        steps = 12
        radius = ARROW_HEAD_RADIUS * scale

        # Get perpendicular vectors for the cone base
        perp1, perp2 = self._get_perpendicular_vectors(direction)

        # Draw cone sides
        glBegin(GL_TRIANGLE_FAN)
        # Tip vertex
        glVertex3f(tip_pos[0], tip_pos[1], tip_pos[2])

        # Base circle vertices
        for i in range(steps + 1):
            angle = 2 * np.pi * i / steps
            offset = (np.cos(angle) * perp1 + np.sin(angle) * perp2) * radius
            point = base_pos + offset
            glVertex3f(point[0], point[1], point[2])

        glEnd()

        # Draw base cap
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(base_pos[0], base_pos[1], base_pos[2])

        for i in range(steps + 1):
            angle = 2 * np.pi * (steps - i) / steps  # Reverse winding
            offset = (np.cos(angle) * perp1 + np.sin(angle) * perp2) * radius
            point = base_pos + offset
            glVertex3f(point[0], point[1], point[2])

        glEnd()

    # ----------------------------------------------------------------------
    #  HELPER: Get perpendicular vectors
    # ----------------------------------------------------------------------

    def _get_perpendicular_vectors(self, direction):
        """Get two perpendicular vectors to the given direction."""
        # Choose an arbitrary vector not parallel to direction
        if abs(direction[1]) < 0.9:
            up = np.array([0, 1, 0], dtype=np.float32)
        else:
            up = np.array([1, 0, 0], dtype=np.float32)

        perp1 = np.cross(direction, up)
        perp1 = perp1 / np.linalg.norm(perp1)

        perp2 = np.cross(direction, perp1)
        perp2 = perp2 / np.linalg.norm(perp2)

        return perp1, perp2

    # ----------------------------------------------------------------------
    #  ROTATION GIZMO DRAWING
    # ----------------------------------------------------------------------

    def _draw_rotation_circle(self, axis_direction, color, scale):
        """Draw a rotation circle perpendicular to the axis."""
        perp1, perp2 = self._get_perpendicular_vectors(axis_direction)
        radius = AXIS_LINE_LENGTH * scale * 0.8

        glLineWidth(3.0)
        glBegin(GL_LINE_LOOP)
        glColor3f(color[0], color[1], color[2])

        steps = 64
        for i in range(steps):
            angle = 2 * np.pi * i / steps
            point = (np.cos(angle) * perp1 + np.sin(angle) * perp2) * radius
            glVertex3f(point[0], point[1], point[2])

        glEnd()
        glLineWidth(1.0)

    # ----------------------------------------------------------------------
    #  SCALE GIZMO DRAWING
    # ----------------------------------------------------------------------

    def _draw_scale_cube(self, direction, color, scale):
        """Draw a small cube at the end of the axis for scale gizmo."""
        glColor3f(color[0], color[1], color[2])

        # Cube position past the arrow tip to avoid overlap
        # Arrow tip ends at (AXIS_LINE_LENGTH + ARROW_HEAD_LENGTH)
        # Position cube slightly further out
        cube_offset = (AXIS_LINE_LENGTH + ARROW_HEAD_LENGTH + 0.15) * scale
        cube_pos = direction * cube_offset
        cube_size = ARROW_HEAD_RADIUS * scale * 1.5

        # Get perpendicular vectors for cube faces
        perp1, perp2 = self._get_perpendicular_vectors(direction)

        # Define cube vertices
        half = cube_size / 2
        vertices = [
            cube_pos + (-half * perp1) + (-half * perp2) + (-half * direction),
            cube_pos + (half * perp1) + (-half * perp2) + (-half * direction),
            cube_pos + (half * perp1) + (half * perp2) + (-half * direction),
            cube_pos + (-half * perp1) + (half * perp2) + (-half * direction),
            cube_pos + (-half * perp1) + (-half * perp2) + (half * direction),
            cube_pos + (half * perp1) + (-half * perp2) + (half * direction),
            cube_pos + (half * perp1) + (half * perp2) + (half * direction),
            cube_pos + (-half * perp1) + (half * perp2) + (half * direction),
        ]

        # Draw cube faces
        faces = [
            [0, 1, 2, 3],  # Back
            [4, 5, 6, 7],  # Front
            [0, 1, 5, 4],  # Bottom
            [2, 3, 7, 6],  # Top
            [0, 3, 7, 4],  # Left
            [1, 2, 6, 5],  # Right
        ]

        for face in faces:
            glBegin(GL_TRIANGLE_FAN)
            for idx in face:
                v = vertices[idx]
                glVertex3f(v[0], v[1], v[2])
            glEnd()
