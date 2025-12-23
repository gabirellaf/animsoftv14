import numpy as np
from ..mesh_object import MeshObject

def create_octagon(name="Octagon"):
    """
    Creates an octagonal prism.
    """
    octagon = MeshObject(name=name)

    vertices = []
    indices = []

    sides = 8
    radius = 0.4
    height = 0.2

    # Top and bottom octagons
    for y in [height, -height]:
        for i in range(sides):
            angle = 2 * np.pi * i / sides
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            vertices += [x, y, z]

    # Top center
    top_center = len(vertices) // 3
    vertices += [0, height, 0]

    # Bottom center
    bottom_center = len(vertices) // 3
    vertices += [0, -height, 0]

    # Top face
    for i in range(sides):
        next_i = (i + 1) % sides
        indices += [top_center, i, next_i]

    # Bottom face
    for i in range(sides):
        next_i = (i + 1) % sides
        indices += [bottom_center, next_i + sides, i + sides]

    # Side faces
    for i in range(sides):
        next_i = (i + 1) % sides
        indices += [i, i + sides, next_i + sides]
        indices += [i, next_i + sides, next_i]

    octagon.vertices = np.array(vertices, dtype=np.float32)
    octagon.indices = np.array(indices, dtype=np.int32)

    return octagon
