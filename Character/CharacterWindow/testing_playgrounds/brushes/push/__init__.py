"""Push brush - pushes vertices inward along their normals."""

import numpy as np


def calculate_vertex_normals(obj):
    """Calculate smooth vertex normals for a mesh."""
    vertices_flat = obj.vertices.reshape(-1, 3)
    normals = np.zeros_like(vertices_flat)

    # Accumulate face normals
    for i in range(0, len(obj.indices), 3):
        idx0 = obj.indices[i]
        idx1 = obj.indices[i + 1]
        idx2 = obj.indices[i + 2]

        v0 = vertices_flat[idx0]
        v1 = vertices_flat[idx1]
        v2 = vertices_flat[idx2]

        edge1 = v1 - v0
        edge2 = v2 - v0
        normal = np.cross(edge1, edge2)

        normals[idx0] += normal
        normals[idx1] += normal
        normals[idx2] += normal

    # Normalize
    for i in range(len(normals)):
        norm = np.linalg.norm(normals[i])
        if norm > 0:
            normals[i] /= norm

    return normals


def apply(obj, hit_pos, hit_normal, transform, brush_radius, brush_strength, brush_falloff):
    """
    Apply push brush effect (opposite of inflate).

    Args:
        obj: Mesh object to modify
        hit_pos: World-space position of brush hit
        hit_normal: Surface normal at hit point
        transform: Object's transformation matrix
        brush_radius: Radius of brush effect
        brush_strength: Strength multiplier
        brush_falloff: Falloff exponent (higher = sharper falloff)
    """
    vertices_flat = obj.vertices.reshape(-1, 3)
    vertex_normals = calculate_vertex_normals(obj)

    for i in range(len(vertices_flat)):
        v_local = vertices_flat[i]

        # Transform to world space
        v_world_h = np.array([v_local[0], v_local[1], v_local[2], 1.0], dtype=np.float32)
        v_world = (transform @ v_world_h)[:3]

        distance = np.linalg.norm(v_world - hit_pos)
        if distance < brush_radius:
            falloff = 1.0 - (distance / brush_radius) ** brush_falloff
            # Negative displacement for push
            displacement = -vertex_normals[i] * brush_strength * falloff * 0.01

            vertices_flat[i] += displacement

    obj.vertices = vertices_flat.flatten()
