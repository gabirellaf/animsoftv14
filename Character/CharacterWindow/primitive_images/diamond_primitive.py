import numpy as np
from ..mesh_object import MeshObject

def create_diamond(name="Diamond", resolution=8):
    """
    Creates a diamond/gem shape (double pyramid).
    """
    diamond = MeshObject(name=name)

    vertices = []
    indices = []

    radius = 0.4
    top_height = 0.3
    bottom_height = -0.5

    # Top apex
    vertices += [0, top_height, 0]

    # Middle ring
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * radius
        z = np.sin(angle) * radius
        vertices += [x, 0, z]

    # Bottom apex
    vertices += [0, bottom_height, 0]

    # Top faces
    for i in range(resolution):
        next_i = (i + 1) % resolution + 1
        indices += [0, i + 1, next_i]

    # Bottom faces
    bottom_apex = resolution + 1
    for i in range(resolution):
        next_i = (i + 1) % resolution + 1
        indices += [bottom_apex, next_i, i + 1]

    diamond.vertices = np.array(vertices, dtype=np.float32)
    diamond.indices = np.array(indices, dtype=np.int32)

    return diamond
