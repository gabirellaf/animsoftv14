import numpy as np
from ..mesh_object import MeshObject

def create_arrow(name="Arrow", resolution=12):
    """
    Creates a 3D arrow shape (cylinder with cone head).
    """
    arrow = MeshObject(name=name)

    vertices = []
    indices = []

    shaft_radius = 0.1
    shaft_height = 0.6
    head_radius = 0.25
    head_height = 0.4

    # Shaft (cylinder)
    for y in [-shaft_height/2, shaft_height/2]:
        for i in range(resolution):
            angle = 2 * np.pi * i / resolution
            x = np.cos(angle) * shaft_radius
            z = np.sin(angle) * shaft_radius
            vertices += [x, y, z]

    # Shaft sides
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [i, i + resolution, next_i]
        indices += [next_i, i + resolution, next_i + resolution]

    # Head base (cone base at top of shaft)
    head_base_start = len(vertices) // 3
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * head_radius
        z = np.sin(angle) * head_radius
        vertices += [x, shaft_height/2, z]

    # Arrow tip
    tip_idx = len(vertices) // 3
    vertices += [0, shaft_height/2 + head_height, 0]

    # Cone sides
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [head_base_start + i, tip_idx, head_base_start + next_i]

    # Bottom cap
    bottom_center = len(vertices) // 3
    vertices += [0, -shaft_height/2, 0]
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices += [bottom_center, next_i + resolution, i + resolution]

    arrow.vertices = np.array(vertices, dtype=np.float32)
    arrow.indices = np.array(indices, dtype=np.int32)

    return arrow
