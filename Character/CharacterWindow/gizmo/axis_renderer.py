# CharacterWindow/gizmo/axis_renderer.py

import numpy as np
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


class AxisRenderer:
    """
    Handles all rendering of the transform gizmo (axis lines + arrows).
    Uses ModernGL and its own shader program.
    """

    def __init__(self, ctx, handles):
        self.ctx = ctx
        self.handles = handles  # dict: {"x": AxisHandle, ...}

        self._build_shaders()
        self._build_geometry()

    # ----------------------------------------------------------------------
    #  SHADERS
    # ----------------------------------------------------------------------

    def _build_shaders(self):
        self.prog = self.ctx.program(
            vertex_shader="""
                #version 330 core
                uniform mat4 proj;
                uniform mat4 view;
                uniform vec3 offset;
                uniform float scale;
                in vec3 in_pos;
                in vec3 in_color;
                out vec3 v_color;
                void main() {
                    v_color = in_color;
                    vec3 scaled = in_pos * scale + offset;
                    gl_Position = proj * view * vec4(scaled, 1.0);
                }
            """,
            fragment_shader="""
                #version 330 core
                in vec3 v_color;
                out vec4 f_color;
                void main() {
                    f_color = vec4(v_color, 1.0);
                }
            """,
        )

    # ----------------------------------------------------------------------
    #  GEOMETRY (AXIS LINES + ARROWHEADS)
    # ----------------------------------------------------------------------

    def _build_geometry(self):
        """Builds VBOs and VAOs for axis lines + arrowheads."""

        verts = []
        colors = []

        def add_axis(axis_name):
            color = AXIS_COLORS[axis_name]
            direction = np.array({
                "x": [1, 0, 0],
                "y": [0, 1, 0],
                "z": [0, 0, 1],
            }[axis_name], dtype=np.float32)

            # Line segment
            start = np.array([0, 0, 0], dtype=np.float32)
            end = direction * AXIS_LINE_LENGTH

            verts.extend([start, end])
            colors.extend([color, color])

            # Arrowhead tip
            tip = direction * (AXIS_LINE_LENGTH + ARROW_HEAD_LENGTH)

            # Arrowhead base circle approximation
            steps = 20
            for i in range(steps):
                angle1 = 2 * np.pi * i / steps
                angle2 = 2 * np.pi * (i + 1) / steps

                # Base ring points
                r1 = ARROW_HEAD_RADIUS * np.array([
                    np.cos(angle1),
                    np.sin(angle1),
                    0.0
                ])
                r2 = ARROW_HEAD_RADIUS * np.array([
                    np.cos(angle2),
                    np.sin(angle2),
                    0.0
                ])

                # Align base circle perpendicular to direction
                ring1 = end + self._orient_circle(direction, r1)
                ring2 = end + self._orient_circle(direction, r2)

                # Triangles: ring1 → ring2 → tip
                verts.extend([ring1, ring2, tip])
                colors.extend([color, color, color])

        # Build geometry for all 3 axes
        add_axis("x")
        add_axis("y")
        add_axis("z")

        self.vertex_count = len(verts)

        verts_np = np.array(verts, dtype=np.float32)
        cols_np = np.array(colors, dtype=np.float32)

        self.vbo_verts = self.ctx.buffer(verts_np.tobytes())
        self.vbo_cols = self.ctx.buffer(cols_np.tobytes())

        self.vao = self.ctx.vertex_array(
            self.prog,
            [
                (self.vbo_verts, "3f4", "in_pos"),
                (self.vbo_cols, "3f4", "in_color"),
            ],
        )

    # ----------------------------------------------------------------------
    #  CIRCLE ORIENTATION FOR ARROWHEAD
    # ----------------------------------------------------------------------

    def _orient_circle(self, axis, point):
        """
        Rotate a point on XY plane to align with axis direction.
        """
        x, y, z = axis

        # Fallback: if axis is Y, no rotation needed
        if np.allclose(axis, [0, 1, 0]):
            return point

        # Create orthonormal basis
        up = np.array([0, 1, 0], dtype=np.float32)
        side = np.cross(up, axis)
        side /= np.linalg.norm(side)
        new_up = np.cross(axis, side)

        # Orientation matrix
        mat = np.stack([side, new_up, axis], axis=1)

        return mat @ point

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

    def draw(
        self,
        proj,
        view,
        world_origin,
        camera_distance,
    ):
        """
        Draws the snapped gizmo at object origin.
        """

        scale = self.compute_scale(camera_distance)

        self.prog["proj"].write(proj)
        self.prog["view"].write(view)
        self.prog["offset"].value = tuple(world_origin)
        self.prog["scale"].value = scale

        self.vao.render()

    # ----------------------------------------------------------------------
    #  BOTTOM-LEFT GLOBAL TRIPOD
    # ----------------------------------------------------------------------

    def draw_global_tripod(self, proj, view, camera_distance):
        """
        Draw the small tripod in the bottom-left corner.
        """

        scale = GLOBAL_GIZMO_SCALE * self.compute_scale(camera_distance)

        # We draw in screen space, so we ignore view/proj matrices and override position
        origin = np.array([0, 0, 0], dtype=np.float32)

        self.prog["proj"].write(proj)
        self.prog["view"].write(view)
        self.prog["offset"].value = tuple(origin)
        self.prog["scale"].value = scale

        self.vao.render()

