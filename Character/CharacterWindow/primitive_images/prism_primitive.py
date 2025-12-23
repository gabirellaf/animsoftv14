import numpy as np
from ..mesh_object import MeshObject

def create_prism(name="Prism", sides=6):
    """
    Creates a prism with n-sided base.
    """
    prism = MeshObject(name=name)

    vertices = []
    indices = []

    radius = 0.4
    height = 1.0
    half_height = height / 2

    # Top and bottom vertices
    for y in [half_height, -half_height]:
        for i in range(sides):
            angle = 2 * np.pi * i / sides
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            vertices += [x, y, z]

    # Top center
    top_center = len(vertices) // 3
    vertices += [0, half_height, 0]

    # Bottom center
    bottom_center = len(vertices) // 3
    vertices += [0, -half_height, 0]

    # Top cap
    for i in range(sides):
        next_i = (i + 1) % sides
        indices += [top_center, i, next_i]

    # Bottom cap
    for i in range(sides):
        next_i = (i + 1) % sides
        indices += [bottom_center, next_i + sides, i + sides]

    # Sides
    for i in range(sides):
        next_i = (i + 1) % sides
        indices += [i, i + sides, next_i + sides]
        indices += [i, next_i + sides, next_i]

    prism.vertices = np.array(vertices, dtype=np.float32)
    prism.indices = np.array(indices, dtype=np.int32)

    return prism
