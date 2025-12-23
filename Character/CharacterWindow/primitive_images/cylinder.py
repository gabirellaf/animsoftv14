import numpy as np
from shapes.base_shape import BaseShape
from utils.mesh import Mesh


class Cylinder(BaseShape):
    def __init__(self):
        super().__init__("Cylinder", color=(0.6, 0.8, 0.6))
        self.create_mesh()

    def create_mesh(self):
        vertices = []
        faces = []

        sectors = 64
        height_segments = 10
        height = 2.0

        # Build cylinder body with height segments
        for h in range(height_segments + 1):
            y = -height / 2 + (h * height / height_segments)
            for i in range(sectors + 1):
                angle = 2 * np.pi * i / sectors
                x = np.cos(angle)
                z = np.sin(angle)
                vertices.append([x, y, z])

        # Create side faces
        for h in range(height_segments):
            for i in range(sectors):
                idx0 = h * (sectors + 1) + i
                idx1 = idx0 + 1
                idx2 = (h + 1) * (sectors + 1) + i
                idx3 = idx2 + 1

                faces.append([idx0, idx2, idx1])
                faces.append([idx1, idx2, idx3])

        # Add top cap center
        top_center_idx = len(vertices)
        vertices.append([0, height / 2, 0])

        # Add bottom cap center
        bottom_center_idx = len(vertices)
        vertices.append([0, -height / 2, 0])

        # Create top cap
        top_ring_start = height_segments * (sectors + 1)
        for i in range(sectors):
            idx0 = top_ring_start + i
            idx1 = top_ring_start + i + 1
            faces.append([top_center_idx, idx0, idx1])

        # Create bottom cap
        for i in range(sectors):
            idx0 = i
            idx1 = i + 1
            faces.append([bottom_center_idx, idx1, idx0])

        self.mesh = Mesh(vertices, faces)
