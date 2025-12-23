import numpy as np
from ..mesh_object import MeshObject

def create_ring(name="Ring", resolution=24):
    """
    Creates a thin ring/disc with hole in center.
    """
    ring = MeshObject(name=name)

    vertices = []
    indices = []

    outer_radius = 0.5
    inner_radius = 0.3
    thickness = 0.05

    # Top outer ring
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * outer_radius
        z = np.sin(angle) * outer_radius
        vertices += [x, thickness, z]

    # Top inner ring
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * inner_radius
        z = np.sin(angle) * inner_radius
        vertices += [x, thickness, z]

    # Bottom outer ring
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * outer_radius
        z = np.sin(angle) * outer_radius
        vertices += [x, -thickness, z]

    # Bottom inner ring
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * inner_radius
        z = np.sin(angle) * inner_radius
        vertices += [x, -thickness, z]

    # Top face quad strip
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i, i + resolution, next_i]
        indices += [next_i, i + resolution, next_i + resolution]

    # Bottom face quad strip (reversed winding)
    offset = resolution * 2
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [offset + i, offset + next_i, offset + i + resolution]
        indices += [offset + next_i, offset + next_i + resolution, offset + i + resolution]

    # Outer edge
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i, offset + i, next_i]
        indices += [next_i, offset + i, offset + next_i]

    # Inner edge (reversed)
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i + resolution, next_i + resolution, offset + i + resolution]
        indices += [next_i + resolution, offset + next_i + resolution, offset + i + resolution]

    ring.vertices = np.array(vertices, dtype=np.float32)
    ring.indices = np.array(indices, dtype=np.int32)

    return ring
