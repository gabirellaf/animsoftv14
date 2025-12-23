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


def create_pyramid(name="Pyramid"):
    """
    Creates a pyramid primitive with a square base and apex at the top.
    Classic Egyptian pyramid shape.
    """
    pyramid = SimpleMesh(name=name)

    # Define the 5 vertices of a pyramid
    vertices = np.array([
        # Square base (4 vertices)
        -0.5, -0.5, -0.5,  # 0: bottom-left-back
         0.5, -0.5, -0.5,  # 1: bottom-right-back
         0.5, -0.5,  0.5,  # 2: bottom-right-front
        -0.5, -0.5,  0.5,  # 3: bottom-left-front

        # Apex (top point)
         0.0,  0.5,  0.0,  # 4: top center
    ], dtype=np.float32)

    # Define triangles
    indices = np.array([
        # Bottom face (2 triangles)
        0, 1, 2,
        2, 3, 0,

        # Four triangular sides
        0, 4, 1,  # Back face
        1, 4, 2,  # Right face
        2, 4, 3,  # Front face
        3, 4, 0,  # Left face
    ], dtype=np.int32)

    pyramid.vertices = vertices
    pyramid.indices = indices

    return pyramid

