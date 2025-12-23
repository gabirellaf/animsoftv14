import numpy as np


class SimpleMesh:
    """Simple mesh object for brush testing."""
    def __init__(self, name):
        self.name = name
        self.vertices = None
        self.indices = None
        self.position = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.rotation = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)


def create_cube(name="Cube"):
    """
    Creates a basic cube mesh.
    Uses 36 vertices (indexed as 12 triangles).
    """

    cube = SimpleMesh(name=name)

    # ----------------------------
    # Vertices
    # ----------------------------
    # Each face is two triangles; we define each face separately to ensure normals work later.
    # Format: (x, y, z)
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
    ], dtype=np.float32)

    # ----------------------------
    # Indices
    # ----------------------------
    # 12 triangles forming the cube (front, back, left, right, top, bottom)
    indices = np.array([
        0, 1, 2,  2, 3, 0,      # Front
        1, 5, 6,  6, 2, 1,      # Right
        5, 4, 7,  7, 6, 5,      # Back
        4, 0, 3,  3, 7, 4,      # Left
        3, 2, 6,  6, 7, 3,      # Top
        4, 5, 1,  1, 0, 4       # Bottom
    ], dtype=np.int32)

    cube.vertices = vertices
    cube.indices = indices

    cube.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)

    print(f"[CubePrimitive] Cube created '{cube.name}' with {len(vertices)//3} vertices.")

    return cube


