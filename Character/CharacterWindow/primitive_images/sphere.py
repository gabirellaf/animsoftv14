import numpy as np
from shapes.base_shape import BaseShape
from utils.mesh import Mesh


class Sphere(BaseShape):
    def __init__(self):
        super().__init__("Sphere", color=(0.8, 0.6, 0.6))
        self.create_mesh()

    def create_mesh(self):
        vertices = []
        faces = []

        rings = 32
        sectors = 32

        for i in range(rings + 1):
            theta = i * np.pi / rings
            sin_theta = np.sin(theta)
            cos_theta = np.cos(theta)

            for j in range(sectors + 1):
                phi = j * 2 * np.pi / sectors
                sin_phi = np.sin(phi)
                cos_phi = np.cos(phi)

                x = cos_phi * sin_theta
                y = cos_theta
                z = sin_phi * sin_theta

                vertices.append([x, y, z])

        for i in range(rings):
            for j in range(sectors):
                first = i * (sectors + 1) + j
                second = first + sectors + 1

                faces.append([first, second, first + 1])
                faces.append([second, second + 1, first + 1])

        self.mesh = Mesh(vertices, faces)
