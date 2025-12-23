import numpy as np
from ..mesh_object import MeshObject

def create_oval(name="Oval", resolution=16):
    """
    Creates an oval/ellipsoid shape.
    """
    oval = MeshObject(name=name)

    vertices = []
    indices = []

    # Ellipsoid parameters
    radius_x = 0.6
    radius_y = 0.4
    radius_z = 0.4

    # Build ellipsoid using latitude-longitude
    for i in range(resolution + 1):
        lat = np.pi * i / resolution - np.pi/2
        for j in range(resolution + 1):
            lon = 2 * np.pi * j / resolution
            x = np.cos(lat) * np.cos(lon) * radius_x
            y = np.sin(lat) * radius_y
            z = np.cos(lat) * np.sin(lon) * radius_z
            vertices += [x, y, z]

    for i in range(resolution):
        for j in range(resolution):
            a = i * (resolution + 1) + j
            b = a + resolution + 1
            indices += [a, b, a+1]
            indices += [b, b+1, a+1]

    oval.vertices = np.array(vertices, dtype=np.float32)
    oval.indices = np.array(indices, dtype=np.int32)

    return oval
