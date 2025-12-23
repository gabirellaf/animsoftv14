import numpy as np
from ..mesh_object import MeshObject

def create_sphere(name="Sphere", resolution=16):
    sphere = MeshObject(name=name)

    vertices = []
    indices = []

    # Build sphere using latitude-longitude rings
    for i in range(resolution + 1):
        lat = np.pi * i / resolution - np.pi/2
        for j in range(resolution + 1):
            lon = 2 * np.pi * j / resolution
            x = np.cos(lat) * np.cos(lon)
            y = np.sin(lat)
            z = np.cos(lat) * np.sin(lon)
            vertices += [x * 0.5, y * 0.5, z * 0.5]

    for i in range(resolution):
        for j in range(resolution):
            a = i * (resolution + 1) + j
            b = a + resolution + 1
            indices += [a, b, a+1]
            indices += [b, b+1, a+1]

    sphere.vertices = np.array(vertices, dtype=np.float32)
    sphere.indices = np.array(indices, dtype=np.int32)

    return sphere

