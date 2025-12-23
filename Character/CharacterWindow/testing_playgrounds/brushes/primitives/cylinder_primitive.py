import numpy as np


class SimpleMesh:
    """Simple mesh object for brush testing."""
    def __init__(self, name):
        self.name = name
        self.vertices = None
        self.indices = None
        self.position = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.rotation = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)


def create_cylinder(name="Cylinder", resolution=20):
    cylinder = SimpleMesh(name=name)

    vertices = []
    indices = []

    # Cylinder body
    for i in range(resolution):
        angle = 2 * np.pi * i / resolution
        x = np.cos(angle) * 0.5
        z = np.sin(angle) * 0.5

        vertices += [x, 0.5, z]   # top ring
        vertices += [x, -0.5, z]  # bottom ring

    # Connect sides
    for i in range(0, 2*resolution, 2):
        next_i = (i + 2) % (2*resolution)
        indices += [i, next_i, i+1]
        indices += [i+1, next_i, next_i+1]

    cylinder.vertices = np.array(vertices, dtype=np.float32)
    cylinder.indices = np.array(indices, dtype=np.int32)

    return cylinder


