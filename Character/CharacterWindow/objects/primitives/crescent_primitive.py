import numpy as np
from ..mesh_object import MeshObject

def create_crescent(name="Crescent", resolution=20):
    """
    Creates a crescent moon shape.
    """
    crescent = MeshObject(name=name)

    vertices = []
    indices = []

    outer_radius = 0.5
    inner_radius = 0.35
    offset = 0.15
    thickness = 0.1

    # Create crescent profile by subtracting circles
    for z in [-thickness, thickness]:
        # Outer arc
        for i in range(resolution + 1):
            angle = np.pi * i / resolution - np.pi/2
            x = np.cos(angle) * outer_radius
            y = np.sin(angle) * outer_radius
            vertices += [x, y, z]

        # Inner arc (offset)
        for i in range(resolution + 1):
            angle = np.pi * i / resolution - np.pi/2
            x = np.cos(angle) * inner_radius + offset
            y = np.sin(angle) * inner_radius
            vertices += [x, y, z]

    # Front face
    for i in range(resolution):
        indices += [i, i + 1, i + resolution + 1]
        indices += [i, i + resolution + 1, i + resolution + 2]

    # Back face (reversed)
    offset_back = (resolution + 1) * 2
    for i in range(resolution):
        indices += [offset_back + i, offset_back + i + resolution + 1, offset_back + i + 1]
        indices += [offset_back + i, offset_back + i + resolution + 2, offset_back + i + resolution + 1]

    # Connect edges
    pts_per_layer = (resolution + 1) * 2
    for i in range(pts_per_layer - 1):
        indices += [i, offset_back + i, i + 1]
        indices += [i + 1, offset_back + i, offset_back + i + 1]

    crescent.vertices = np.array(vertices, dtype=np.float32)
    crescent.indices = np.array(indices, dtype=np.int32)

    return crescent
