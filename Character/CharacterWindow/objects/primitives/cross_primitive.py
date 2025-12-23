import numpy as np
from ..mesh_object import MeshObject

def create_cross(name="Cross"):
    """
    Creates a 3D cross/plus shape.
    """
    cross = MeshObject(name=name)

    vertices = []
    indices = []

    # Cross dimensions
    arm_length = 0.5
    arm_width = 0.15
    arm_thickness = 0.1

    # Create cross from 3 perpendicular bars
    # Horizontal bar (X axis)
    for x in [-arm_length, arm_length]:
        for y in [-arm_width, arm_width]:
            for z in [-arm_thickness, arm_thickness]:
                vertices += [x, y, z]

    # Vertical bar (Y axis)
    for y in [-arm_length, arm_length]:
        for x in [-arm_width, arm_width]:
            for z in [-arm_thickness, arm_thickness]:
                vertices += [x, y, z]

    # Depth bar (Z axis)
    for z in [-arm_length, arm_length]:
        for x in [-arm_width, arm_width]:
            for y in [-arm_thickness, arm_thickness]:
                vertices += [x, y, z]

    # Create indices for each bar (cube-like)
    for bar_offset in [0, 8, 16]:
        # Front face
        indices += [bar_offset + 0, bar_offset + 1, bar_offset + 2]
        indices += [bar_offset + 2, bar_offset + 1, bar_offset + 3]
        # Back face
        indices += [bar_offset + 4, bar_offset + 6, bar_offset + 5]
        indices += [bar_offset + 5, bar_offset + 6, bar_offset + 7]
        # Left face
        indices += [bar_offset + 0, bar_offset + 4, bar_offset + 1]
        indices += [bar_offset + 1, bar_offset + 4, bar_offset + 5]
        # Right face
        indices += [bar_offset + 2, bar_offset + 3, bar_offset + 6]
        indices += [bar_offset + 3, bar_offset + 7, bar_offset + 6]
        # Top face
        indices += [bar_offset + 1, bar_offset + 5, bar_offset + 3]
        indices += [bar_offset + 3, bar_offset + 5, bar_offset + 7]
        # Bottom face
        indices += [bar_offset + 0, bar_offset + 2, bar_offset + 4]
        indices += [bar_offset + 2, bar_offset + 6, bar_offset + 4]

    cross.vertices = np.array(vertices, dtype=np.float32)
    cross.indices = np.array(indices, dtype=np.int32)

    return cross
