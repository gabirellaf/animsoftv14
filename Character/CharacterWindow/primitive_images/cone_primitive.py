import numpy as np
from ..mesh_object import MeshObject

def create_cone(name="Cone", resolution=20):
    """
    Creates a cone primitive with a circular base and apex at the top.
    """
    cone = MeshObject(name=name)

    vertices = []
    indices = []

    # Apex at the top
    apex_index = 0
    vertices += [0.0, 0.5, 0.0]  # top point

    # Base circle
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * 0.5
        z = np.sin(angle) * 0.5
        vertices += [x, -0.5, z]

    # Connect sides (apex to base)
    for i in range(1, resolution + 1):
        next_i = i + 1 if i < resolution else 1
        indices += [apex_index, i, next_i]

    # Base triangles (fan from center)
    center_index = len(vertices) // 3
    vertices += [0.0, -0.5, 0.0]  # center of base

    for i in range(1, resolution + 1):
        next_i = i + 1 if i < resolution else 1
        indices += [center_index, next_i, i]

    cone.vertices = np.array(vertices, dtype=np.float32)
    cone.indices = np.array(indices, dtype=np.int32)

    return cone
