import numpy as np
from ..mesh_object import MeshObject

def create_heart(name="Heart", resolution=40):
    """
    Creates a solid 3D heart shape using parametric heart curve.
    Properly extruded with smooth surfaces.
    """
    heart = MeshObject(name=name)

    vertices = []
    indices = []

    # Heart curve parametric equation (classic heart shape)
    def heart_2d(t):
        # Scale factor to keep heart at reasonable size (-0.5 to 0.5 range)
        scale = 0.018
        x = scale * 16 * (np.sin(t) ** 3)
        y = scale * (13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t))
        return x, y

    # Generate heart outline points
    outline = []
    for i in range(resolution):
        t = (i / resolution) * 2 * np.pi
        x, y = heart_2d(t)
        outline.append([x, y])  # Already centered by the parametric equation

    # Extrusion depth
    depth = 0.12

    # Build vertices for front face, back face
    vertex_count = 0

    # Front face vertices (z = depth)
    front_center_idx = vertex_count
    vertices.extend([0, 0, depth])  # Center at origin
    vertex_count += 1

    front_outline_start = vertex_count
    for point in outline:
        vertices.extend([point[0], point[1], depth])
        vertex_count += 1

    # Back face vertices (z = -depth)
    back_center_idx = vertex_count
    vertices.extend([0, 0, -depth])  # Center at origin
    vertex_count += 1

    back_outline_start = vertex_count
    for point in outline:
        vertices.extend([point[0], point[1], -depth])
        vertex_count += 1

    # Create front face triangles (fan from center)
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices.extend([
            front_center_idx,
            front_outline_start + i,
            front_outline_start + next_i
        ])

    # Create back face triangles (reverse winding)
    for i in range(resolution):
        next_i = (i + 1) % resolution
        indices.extend([
            back_center_idx,
            back_outline_start + next_i,
            back_outline_start + i
        ])

    # Create side faces (connecting front outline to back outline)
    for i in range(resolution):
        next_i = (i + 1) % resolution

        # Current and next vertices on front
        f1 = front_outline_start + i
        f2 = front_outline_start + next_i

        # Current and next vertices on back
        b1 = back_outline_start + i
        b2 = back_outline_start + next_i

        # Two triangles forming a quad
        indices.extend([f1, b1, f2])
        indices.extend([f2, b1, b2])

    heart.vertices = np.array(vertices, dtype=np.float32)
    heart.indices = np.array(indices, dtype=np.int32)

    return heart
