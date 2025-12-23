import numpy as np
from ..mesh_object import MeshObject

def create_teardrop(name="Teardrop", resolution=16):
    """
    Creates a teardrop shape.
    """
    teardrop = MeshObject(name=name)

    vertices = []
    indices = []

    # Generate teardrop profile
    for i in range(resolution + 1):
        t = i / resolution
        # Parametric teardrop in Y axis
        y = (1 - t) * 0.5 - t * 0.3  # Top to bottom
        radius = 0.3 * np.sin(np.pi * t) * (1 - t * 0.5)

        for j in range(resolution + 1):
            angle = 2 * np.pi * j / resolution
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            vertices += [x, y, z]

    for i in range(resolution):
        for j in range(resolution):
            a = i * (resolution + 1) + j
            b = a + resolution + 1
            indices += [a, b, a+1]
            indices += [b, b+1, a+1]

    teardrop.vertices = np.array(vertices, dtype=np.float32)
    teardrop.indices = np.array(indices, dtype=np.int32)

    return teardrop
