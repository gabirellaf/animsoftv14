import numpy as np
import traceback
import uuid


class MeshObject:
    """
    Base class for all 3D objects in AnimSoft.
    This class represents:
        - a transform (position/rot/scale)
        - a mesh (vertices + indices)
        - a shader program reference (set later by GridWidget)
        - a VAO (set after context provided)
    """

    def __init__(self, name="MeshObject"):
        # Unique ID for selection, tracking, drag-drop, etc.
        self.id = str(uuid.uuid4())
        self.name = name

        # Basic transform
        self.position = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.rotation = np.array([0.0, 0.0, 0.0], dtype=np.float32)  # Euler for now
        self.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)

        # Mesh data (to be assigned by subclasses or generators)
        self.vertices = None
        self.indices = None

        # ModernGL references (None until context assigned)
        self.program = None
        self.vbo = None
        self.ibo = None
        self.vao = None

        # External context reference (GridWidget will assign this)
        self.ctx = None

        # Track validity
        self.initialized = False

        self.override_color = None

        print(f"[MeshObject] Created object '{self.name}' with id {self.id}")

    # ===================================================================
    #                     SETUP WITH CONTEXT (IMPORTANT)
    # ===================================================================

    def initialize_gl(self, ctx):
        """
        Called by GridWidget ONCE when object is added.
        Creates shader program, VBO, VAO.
        """

        self.ctx = ctx

        # Safety check: mesh MUST exist
        if self.vertices is None or self.indices is None:
            print(f"[MeshObject:ERROR] Mesh data missing for {self.name}")
            return

        try:
            # Create GPU buffers
            self.vbo = ctx.buffer(self.vertices.astype(np.float32).tobytes())
            self.ibo = ctx.buffer(self.indices.astype(np.int32).tobytes())

            # Simple shader for debugging — will upgrade later
            self.program = ctx.program(
                vertex_shader="""
                    #version 330
                    uniform mat4 proj;
                    uniform mat4 view;
                    uniform mat4 model;

                    in vec3 in_pos;

                    void main() {
                        gl_Position = proj * view * model * vec4(in_pos, 1.0);
                    }
                """,
                fragment_shader="""
                    #version 330
                    uniform int selected;
                    uniform vec3 override_color;
                    out vec4 f_color;
                    void main() {
                        if (selected == 1) {
                            f_color = vec4(override_color, 1.0);
                        } else {
                            f_color = vec4(0.8, 0.8, 0.9, 1.0);
                        }
                    }
                """
            )

            # VAO binding
            self.vao = ctx.vertex_array(
                self.program,
                [(self.vbo, "3f4", "in_pos")],
                index_buffer=self.ibo
            )

            self.initialized = True
            print(f"[MeshObject] Successfully initialized GL resources for {self.name}")

        except Exception as e:
            print(f"[MeshObject:ERROR] GL init failed for {self.name}: {e}")
            traceback.print_exc()

    # ===================================================================
    #                           DRAW
    # ===================================================================

    def draw(self, proj, view):
        """Draw object if initialized."""

        if not self.initialized:
            print(f"[MeshObject:WARN] Draw skipped — '{self.name}' not initialized.")
            return

        try:
            # Build model matrix from position/rotation/scale
            model = self._model_matrix()

            self.program["proj"].write(proj)
            self.program["view"].write(view)
            self.program["model"].write(model)

            if self.override_color:
                self.program["selected"].value = 1
                self.program["override_color"].value = self.override_color
            else:
                self.program["selected"].value = 0
                self.program["override_color"].value = (0.0, 0.0, 0.0)

            self.vao.render()

        except Exception as e:
            print(f"[MeshObject:ERROR] Failed to draw {self.name}: {e}")
            traceback.print_exc()

    # ===================================================================
    #                       MODEL MATRIX BUILDER
    # ===================================================================

    def _model_matrix(self):
        """Constructs the model matrix for this object."""
        px, py, pz = self.position
        sx, sy, sz = self.scale
        rx, ry, rz = np.radians(self.rotation)

        # Rotation matrices
        cosx, sinx = np.cos(rx), np.sin(rx)
        cosy, siny = np.cos(ry), np.sin(ry)
        cosz, sinz = np.cos(rz), np.sin(rz)

        rot_x = np.array([
            [1, 0, 0, 0],
            [0, cosx, -sinx, 0],
            [0, sinx, cosx, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)

        rot_y = np.array([
            [cosy, 0, siny, 0],
            [0, 1, 0, 0],
            [-siny, 0, cosy, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)

        rot_z = np.array([
            [cosz, -sinz, 0, 0],
            [sinz, cosz, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)

        scale_mat = np.array([
            [sx, 0,  0,  0],
            [0,  sy, 0,  0],
            [0,  0,  sz, 0],
            [0,  0,  0,  1],
        ], dtype=np.float32)

        translate = np.array([
            [1, 0, 0, px],
            [0, 1, 0, py],
            [0, 0, 1, pz],
            [0, 0, 0, 1],
        ], dtype=np.float32)

        return translate @ rot_z @ rot_y @ rot_x @ scale_mat

