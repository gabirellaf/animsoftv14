import numpy as np
from ..mesh_object import MeshObject

def create_gear(name="Gear", teeth=12):
    """
    Creates a simple gear shape.
    """
    gear = MeshObject(name=name)

    vertices = []
    indices = []

    outer_radius = 0.5
    inner_radius = 0.35
    tooth_height = 0.1
    thickness = 0.1

    # Create gear profile with teeth
    for z in [thickness, -thickness]:
        # Inner and outer vertices for teeth
        for i in range(teeth * 2):
            angle = np.pi * i / teeth
            if i % 2 == 0:
                radius = outer_radius + tooth_height
            else:
                radius = outer_radius

            x = np.cos(angle) * radius
            y = np.sin(angle) * radius
            vertices += [x, y, z]

        # Inner circle
        center_idx = len(vertices) // 3
        vertices += [0, 0, z]

        for i in range(teeth * 2):
            angle = np.pi * i / teeth
            x = np.cos(angle) * inner_radius
            y = np.sin(angle) * inner_radius
            vertices += [x, y, z]

    # Front face
    verts_per_layer = teeth * 2 + 1 + teeth * 2
    for i in range(teeth * 2):
        next_i = (i + 1) % (teeth * 2)
        # Outer ring
        indices += [i, i + teeth * 2 + 1, next_i]
        indices += [next_i, i + teeth * 2 + 1, next_i + teeth * 2 + 1]

    # Back face (reversed)
    offset = verts_per_layer
    for i in range(teeth * 2):
        next_i = (i + 1) % (teeth * 2)
        indices += [offset + i, offset + next_i, offset + i + teeth * 2 + 1]
        indices += [offset + next_i, offset + next_i + teeth * 2 + 1, offset + i + teeth * 2 + 1]

    # Connect edges
    for i in range(teeth * 2):
        next_i = (i + 1) % (teeth * 2)
        indices += [i, offset + i, next_i]
        indices += [next_i, offset + i, offset + next_i]

    gear.vertices = np.array(vertices, dtype=np.float32)
    gear.indices = np.array(indices, dtype=np.int32)

    return gear
