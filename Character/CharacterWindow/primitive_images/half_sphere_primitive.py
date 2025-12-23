import numpy as np
from ..mesh_object import MeshObject

def create_half_sphere(name="HalfSphere", resolution=16):
    """
    Creates a hemisphere (half sphere) - top half only.
    """
    half_sphere = MeshObject(name=name)

    vertices = []
    indices = []

    # Build hemisphere using latitude-longitude rings (only top half)
    # Latitude goes from 0 (equator) to π/2 (north pole)
    for i in range(resolution // 2 + 1):
        lat = np.pi * i / resolution
        for j in range(resolution + 1):
            lon = 2 * np.pi * j / resolution
            x = np.cos(lat) * np.cos(lon) * 0.5
            y = np.sin(lat) * 0.5
            z = np.cos(lat) * np.sin(lon) * 0.5
            vertices += [x, y, z]

    # Generate triangle indices
    for i in range(resolution // 2):
        for j in range(resolution):
            a = i * (resolution + 1) + j
            b = a + resolution + 1
            indices += [a, b, a + 1]
            indices += [b, b + 1, a + 1]

    # Add flat base (circle at y=0)
    base_center_index = len(vertices) // 3
    vertices += [0.0, 0.0, 0.0]  # center point

    # Create triangles from center to edge of base
    for j in range(resolution):
        edge_vertex = j
        next_edge = j + 1
        indices += [base_center_index, edge_vertex, next_edge]

    half_sphere.vertices = np.array(vertices, dtype=np.float32)
    half_sphere.indices = np.array(indices, dtype=np.int32)

    return half_sphere
