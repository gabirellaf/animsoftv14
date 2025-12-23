import numpy as np
from ..mesh_object import MeshObject

def create_mesh_plane(name="MeshPlane", subdivisions=10):
    """
    Creates a subdivided plane mesh (useful for sculpting/deformation).
    subdivisions: number of divisions in each direction
    """
    plane = MeshObject(name=name)

    vertices = []
    indices = []

    # Generate grid of vertices
    for i in range(subdivisions + 1):
        for j in range(subdivisions + 1):
            # Normalized coordinates from -0.5 to 0.5
            x = (j / subdivisions) - 0.5
            z = (i / subdivisions) - 0.5
            y = 0.0  # Flat plane at y=0

            vertices += [x, y, z]

    # Generate triangle indices
    for i in range(subdivisions):
        for j in range(subdivisions):
            # Vertices of current quad
            top_left = i * (subdivisions + 1) + j
            top_right = top_left + 1
            bottom_left = (i + 1) * (subdivisions + 1) + j
            bottom_right = bottom_left + 1

            # Two triangles per quad
            indices += [top_left, bottom_left, top_right]
            indices += [top_right, bottom_left, bottom_right]

    plane.vertices = np.array(vertices, dtype=np.float32)
    plane.indices = np.array(indices, dtype=np.int32)

    return plane
