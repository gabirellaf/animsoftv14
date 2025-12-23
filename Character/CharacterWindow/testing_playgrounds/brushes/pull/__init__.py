"""Pull brush - pulls vertices toward cursor position."""

import numpy as np


def apply(obj, hit_pos, hit_normal, transform, brush_radius, brush_strength, brush_falloff):
    """
    Apply pull brush effect.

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
    inv_transform = np.linalg.inv(transform)

    # Transform hit position to local space
    hit_pos_h = np.array([hit_pos[0], hit_pos[1], hit_pos[2], 1.0], dtype=np.float32)
    hit_pos_local = (inv_transform @ hit_pos_h)[:3]

    for i in range(len(vertices_flat)):
        v_local = vertices_flat[i]

        # Transform to world space for distance calculation
        v_world_h = np.array([v_local[0], v_local[1], v_local[2], 1.0], dtype=np.float32)
        v_world = (transform @ v_world_h)[:3]

        distance = np.linalg.norm(v_world - hit_pos)
        if distance < brush_radius:
            falloff = 1.0 - (distance / brush_radius) ** brush_falloff
            direction = hit_pos_local - v_local
            displacement = direction * brush_strength * falloff * 0.01

            vertices_flat[i] += displacement

    obj.vertices = vertices_flat.flatten()
