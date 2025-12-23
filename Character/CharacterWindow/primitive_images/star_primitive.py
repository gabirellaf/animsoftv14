import numpy as np
from ..mesh_object import MeshObject

def create_star(name="Star", points=5, outer_radius=0.5, inner_radius=0.2, height=0.3):
    """
    Creates a 3D star shape with extruded points.
    """
    star = MeshObject(name=name)

    vertices = []
    indices = []

    # Create star outline vertices (top and bottom)
    for layer_y in [height/2, -height/2]:
        for i in range(points * 2):
            angle = (2 * np.pi * i) / (points * 2)
            radius = outer_radius if i % 2 == 0 else inner_radius
            x = np.cos(angle) * radius
            z = np.sin(angle) * radius
            vertices += [x, layer_y, z]

    # Center points for top and bottom caps
    top_center_idx = len(vertices) // 3
    vertices += [0, height/2, 0]
    bottom_center_idx = len(vertices) // 3
    vertices += [0, -height/2, 0]

    num_outline_verts = points * 2

    # Top cap triangles
    for i in range(num_outline_verts):
        next_i = (i + 1) % num_outline_verts
        indices += [top_center_idx, i, next_i]

    # Bottom cap triangles (reversed winding)
    for i in range(num_outline_verts):
        next_i = (i + 1) % num_outline_verts
        indices += [bottom_center_idx, next_i + num_outline_verts, i + num_outline_verts]

    # Side faces
    for i in range(num_outline_verts):
        next_i = (i + 1) % num_outline_verts
        top_i = i
        top_next = next_i
        bottom_i = i + num_outline_verts
        bottom_next = next_i + num_outline_verts

        indices += [top_i, bottom_i, bottom_next]
        indices += [top_i, bottom_next, top_next]

    star.vertices = np.array(vertices, dtype=np.float32)
    star.indices = np.array(indices, dtype=np.int32)

    return star
