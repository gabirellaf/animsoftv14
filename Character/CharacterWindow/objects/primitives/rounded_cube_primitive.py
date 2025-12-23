import numpy as np
from ..mesh_object import MeshObject

def create_rounded_cube(name="RoundedCube", resolution=4, radius=0.1):
    """
    Creates a cube with rounded edges.
    resolution: number of segments for each rounded edge
    radius: radius of the rounding
    """
    rounded_cube = MeshObject(name=name)

    vertices = []
    indices = []

    # Half size of the inner cube (before rounding)
    half_size = 0.5 - radius

    # Generate vertices for all 8 corners with spherical rounding
    corners = [
        (-half_size, -half_size, -half_size),
        (half_size, -half_size, -half_size),
        (half_size, half_size, -half_size),
        (-half_size, half_size, -half_size),
        (-half_size, -half_size, half_size),
        (half_size, -half_size, half_size),
        (half_size, half_size, half_size),
        (-half_size, half_size, half_size),
    ]

    corner_start_indices = []

    # For each corner, create a sphere octant
    for cx, cy, cz in corners:
        start_idx = len(vertices) // 3
        corner_start_indices.append(start_idx)

        # Determine which octant we're in
        x_sign = 1 if cx > 0 else -1
        y_sign = 1 if cy > 0 else -1
        z_sign = 1 if cz > 0 else -1

        # Generate rounded corner vertices
        for i in range(resolution + 1):
            lat = (np.pi / 2) * i / resolution
            for j in range(resolution + 1):
                lon = (np.pi / 2) * j / resolution

                # Spherical to Cartesian for octant
                x = cx + x_sign * radius * np.cos(lat) * np.cos(lon)
                y = cy + y_sign * radius * np.sin(lat)
                z = cz + z_sign * radius * np.cos(lat) * np.sin(lon)

                vertices += [x, y, z]

        # Generate indices for this corner's octant
        for i in range(resolution):
            for j in range(resolution):
                a = start_idx + i * (resolution + 1) + j
                b = a + resolution + 1
                indices += [a, b, a + 1]
                indices += [b, b + 1, a + 1]

    rounded_cube.vertices = np.array(vertices, dtype=np.float32)
    rounded_cube.indices = np.array(indices, dtype=np.int32)

    return rounded_cube
