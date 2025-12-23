import numpy as np
from ..mesh_object import MeshObject

def create_octahedron(name="Octahedron"):
    """
    Creates an octahedron (8-sided polyhedron).
    """
    octahedron = MeshObject(name=name)

    # 6 vertices
    vertices = np.array([
        0, 0.5, 0,    # top
        0, -0.5, 0,   # bottom
        0.5, 0, 0,    # right
        -0.5, 0, 0,   # left
        0, 0, 0.5,    # front
        0, 0, -0.5,   # back
    ], dtype=np.float32)

    # 8 triangular faces
    indices = np.array([
        0, 2, 4,  # top-right-front
        0, 4, 3,  # top-front-left
        0, 3, 5,  # top-left-back
        0, 5, 2,  # top-back-right
        1, 4, 2,  # bottom-front-right
        1, 3, 4,  # bottom-left-front
        1, 5, 3,  # bottom-back-left
        1, 2, 5,  # bottom-right-back
    ], dtype=np.int32)

    octahedron.vertices = vertices
    octahedron.indices = indices

    return octahedron
