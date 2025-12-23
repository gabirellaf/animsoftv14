import numpy as np
from ..mesh_object import MeshObject

def create_tube(name="Tube", resolution=20, outer_radius=0.4, inner_radius=0.25):
    """
    Creates a hollow tube/pipe.
    """
    tube = MeshObject(name=name)

    vertices = []
    indices = []

    height = 1.0
    half_height = height / 2

    # Outer ring - top and bottom
    for y in [half_height, -half_height]:
        for i in range(resolution):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * outer_radius
            z = np.sin(angle) * outer_radius
            vertices += [x, y, z]

    # Inner ring - top and bottom
    for y in [half_height, -half_height]:
        for i in range(resolution):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * inner_radius
            z = np.sin(angle) * inner_radius
            vertices += [x, y, z]

    # Outer walls
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i, i + resolution, next_i]
        indices += [next_i, i + resolution, next_i + resolution]

    # Inner walls (reversed)
    offset = resolution * 2
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [offset + i, offset + next_i, offset + i + resolution]
        indices += [offset + next_i, offset + next_i + resolution, offset + i + resolution]

    # Top cap
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i, offset + next_i, offset + i]
        indices += [i, next_i, offset + next_i]

    # Bottom cap
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i + resolution, offset + i + resolution, offset + next_i + resolution]
        indices += [i + resolution, offset + next_i + resolution, next_i + resolution]

    tube.vertices = np.array(vertices, dtype=np.float32)
    tube.indices = np.array(indices, dtype=np.int32)

    return tube
