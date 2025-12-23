import numpy as np
from ..mesh_object import MeshObject

def create_torus(name="Torus", major_resolution=24, minor_resolution=16, major_radius=0.4, minor_radius=0.15):
    """
    Creates a torus (donut shape) primitive.
    major_radius: distance from center to the tube center
    minor_radius: radius of the tube itself
    """
    torus = MeshObject(name=name)

    vertices = []
    indices = []

    # Generate vertices
    for i in range(major_resolution):
        theta = 2 * np.pi * i / major_resolution

        for j in range(minor_resolution):
            phi = 2 * np.pi * j / minor_resolution

            # Parametric equations for torus
            x = (major_radius + minor_radius * np.cos(phi)) * np.cos(theta)
            y = minor_radius * np.sin(phi)
            z = (major_radius + minor_radius * np.cos(phi)) * np.sin(theta)

            vertices += [x, y, z]

    # Generate indices
    for i in range(major_resolution):
        for j in range(minor_resolution):
            # Current vertex
            current = i * minor_resolution + j
            # Next vertex in minor circle
            next_minor = i * minor_resolution + (j + 1) % minor_resolution
            # Next vertex in major circle
            next_major = ((i + 1) % major_resolution) * minor_resolution + j
            # Diagonal vertex
            next_both = ((i + 1) % major_resolution) * minor_resolution + (j + 1) % minor_resolution

            # Two triangles per quad
            indices += [current, next_minor, next_both]
            indices += [current, next_both, next_major]

    torus.vertices = np.array(vertices, dtype=np.float32)
    torus.indices = np.array(indices, dtype=np.int32)

    return torus
