import numpy as np
from ..mesh_object import MeshObject

def create_capsule(name="Capsule", resolution=16, height=1.0, radius=0.25):
    """
    Creates a capsule (cylinder with hemispherical caps on both ends).
    """
    capsule = MeshObject(name=name)

    vertices = []
    indices = []

    cylinder_height = height - 2 * radius
    half_height = cylinder_height / 2

    # Cylinder body vertices
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * radius
        z = np.sin(angle) * radius

        vertices += [x, half_height, z]   # top ring
        vertices += [x, -half_height, z]  # bottom ring

    # Connect cylinder sides
    for i in range(0, 2 * resolution, 2):
        next_i = (i + 2) % (2 * resolution)
        indices += [i, next_i, i + 1]
        indices += [i + 1, next_i, next_i + 1]

    # Top hemisphere
    top_start_index = len(vertices) // 3
    for i in range(resolution // 2 + 1):
        lat = np.pi * i / resolution - np.pi / 2
        for j in range(resolution):
            lon = 2 * np.pi * j / resolution
            x = np.cos(lat) * np.cos(lon) * radius
            y = np.sin(lat) * radius + half_height
            z = np.cos(lat) * np.sin(lon) * radius
            vertices += [x, y, z]

    # Connect top hemisphere
    for i in range(resolution // 2):
        for j in range(resolution):
            a = top_start_index + i * resolution + j
            b = a + resolution
            next_j = (j + 1) % resolution
            indices += [a, b, a + next_j - j + resolution]
            indices += [a, a + next_j - j + resolution, a + next_j - j]

    # Bottom hemisphere
    bottom_start_index = len(vertices) // 3
    for i in range(resolution // 2 + 1):
        lat = -np.pi * i / resolution
        for j in range(resolution):
            lon = 2 * np.pi * j / resolution
            x = np.cos(lat) * np.cos(lon) * radius
            y = np.sin(lat) * radius - half_height
            z = np.cos(lat) * np.sin(lon) * radius
            vertices += [x, y, z]

    # Connect bottom hemisphere
    for i in range(resolution // 2):
        for j in range(resolution):
            a = bottom_start_index + i * resolution + j
            b = a + resolution
            next_j = (j + 1) % resolution
            indices += [a, a + next_j - j, a + next_j - j + resolution]
            indices += [a, a + next_j - j + resolution, b]

    capsule.vertices = np.array(vertices, dtype=np.float32)
    capsule.indices = np.array(indices, dtype=np.int32)

    return capsule
