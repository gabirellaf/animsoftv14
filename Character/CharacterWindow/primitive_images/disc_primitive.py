import numpy as np
from ..mesh_object import MeshObject

def create_disc(name="Disc", resolution=24):
    """
    Creates a flat disc/circle.
    """
    disc = MeshObject(name=name)

    vertices = []
    indices = []

    radius = 0.5
    thickness = 0.05

    # Top center
    vertices += [0, thickness, 0]
    # Top ring
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * radius
        z = np.sin(angle) * radius
        vertices += [x, thickness, z]

    # Bottom center
    bottom_center = len(vertices) // 3
    vertices += [0, -thickness, 0]
    # Bottom ring
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * radius
        z = np.sin(angle) * radius
        vertices += [x, -thickness, z]

    # Top face
    for i in range(resolution):
        next_i = (i + 1) % resolution + 1
        indices += [0, i + 1, next_i]

    # Bottom face (reversed)
    for i in range(resolution):
        next_i = (i + 1) % resolution + 1 + resolution
        indices += [bottom_center, next_i, i + 1 + resolution]

    # Edge
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i + 1, i + 1 + resolution + 1, next_i + 1]
        indices += [next_i + 1, i + 1 + resolution + 1, next_i + 1 + resolution + 1]

    disc.vertices = np.array(vertices, dtype=np.float32)
    disc.indices = np.array(indices, dtype=np.int32)

    return disc
