import moderngl
import numpy as np


class PlaceholderCube:
    """
    A simple cube object used for testing input, movement, and viewport rendering.
    This will later be replaced by the Character Mesh system.

    Provides:
        - position.x/y/z
        - a basic ModernGL VAO
        - draw(proj, view) method
    """

    def __init__(self, ctx):
        # Public position object (easy for InputRouter)
        class Position:
            x = 0.0
            y = 0.0
            z = 0.0

        self.position = Position()

        # Build the shader + VAO
        self.ctx = ctx
        self._build_shader()
        self._build_cube()

    # ----------------------------------------------------------------------

    def _build_shader(self):
        """Create simple color shader."""
        self.prog = self.ctx.program(
            vertex_shader="""
                #version 330
                uniform mat4 proj;
                uniform mat4 view;
                uniform vec3 offset;

                in vec3 in_pos;

                void main() {
                    vec3 pos = in_pos + offset;
                    gl_Position = proj * view * vec4(pos, 1.0);
                }
            """,
            fragment_shader="""
                #version 330
                out vec4 f_color;
                void main() {
                    f_color = vec4(0.8, 0.8, 0.9, 1.0);
                }
            """
        )

    # ----------------------------------------------------------------------

    def _build_cube(self):
        """Build a basic cube VAO."""
        vertices = np.array([
            # Front face
            -0.5, -0.5,  0.5,
             0.5, -0.5,  0.5,
             0.5,  0.5,  0.5,
            -0.5,  0.5,  0.5,

            # Back face
            -0.5, -0.5, -0.5,
             0.5, -0.5, -0.5,
             0.5,  0.5, -0.5,
            -0.5,  0.5, -0.5,
        ], dtype='f4')

        # index order for triangle rendering
        indices = np.array([
            0, 1, 2,   2, 3, 0,   # front
            1, 5, 6,   6, 2, 1,   # right
            5, 4, 7,   7, 6, 5,   # back
            4, 0, 3,   3, 7, 4,   # left
            3, 2, 6,   6, 7, 3,   # top
            4, 5, 1,   1, 0, 4    # bottom
        ], dtype='i4')

        self.vbo = self.ctx.buffer(vertices.tobytes())
        self.ibo = self.ctx.buffer(indices.tobytes())

        self.vao = self.ctx.vertex_array(
            self.prog,
            [(self.vbo, '3f', 'in_pos')],
            index_buffer=self.ibo
        )

    # ----------------------------------------------------------------------

    def draw(self, proj, view):
        """Draw the cube at its stored position."""
        self.prog['proj'].write(proj)
        self.prog['view'].write(view)
        self.prog['offset'].value = (
            self.position.x,
            self.position.y,
            self.position.z
        )

        self.vao.render()

