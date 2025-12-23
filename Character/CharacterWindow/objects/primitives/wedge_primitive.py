import numpy as np
from ..mesh_object import MeshObject

def create_wedge(name="Wedge"):
    """
    Creates a wedge primitive (triangular prism / ramp shape).
    Like half a cube cut diagonally.
    """
    wedge = MeshObject(name=name)

    # Define the 6 vertices of a wedge
    # Bottom rectangle and top edge
    vertices = np.array([
        # Bottom face (4 vertices)
        -0.5, -0.5, -0.5,  # 0: bottom-left-back
         0.5, -0.5, -0.5,  # 1: bottom-right-back
         0.5, -0.5,  0.5,  # 2: bottom-right-front
        -0.5, -0.5,  0.5,  # 3: bottom-left-front

        # Top edge (2 vertices)
        -0.5,  0.5, -0.5,  # 4: top-left-back
        -0.5,  0.5,  0.5,  # 5: top-left-front
    ], dtype=np.float32)

    # Define triangles
    indices = np.array([
        # Bottom face
        0, 1, 2,  2, 3, 0,

        # Back face (triangle)
        0, 4, 1,

        # Front face (triangle)
        3, 2, 5,

        # Left face (rectangle - 2 triangles)
        0, 3, 5,  5, 4, 0,

        # Sloped top face (rectangle - 2 triangles)
        4, 5, 2,  2, 1, 4,
    ], dtype=np.int32)

    wedge.vertices = vertices
    wedge.indices = indices

    return wedge
