import numpy as np
from shapes.base_shape import BaseShape
from utils.mesh import Mesh


class Cube(BaseShape):
    def __init__(self):
        super().__init__("Cube", color=(0.6, 0.7, 0.8))
        self.create_mesh()

    def create_mesh(self):
        subdivisions = 10
        step = 2.0 / subdivisions
        vertices = []
        faces = []

        # Generate subdivided cube vertices and faces
        # Front and back faces
        for face_z in [-1, 1]:
            for i in range(subdivisions + 1):
                for j in range(subdivisions + 1):
                    x = -1 + j * step
                    y = -1 + i * step
                    vertices.append([x, y, face_z])

        # Left and right faces
        for face_x in [-1, 1]:
            for i in range(subdivisions + 1):
                for j in range(subdivisions + 1):
                    z = -1 + j * step
                    y = -1 + i * step
                    vertices.append([face_x, y, z])

        # Top and bottom faces
        for face_y in [-1, 1]:
            for i in range(subdivisions + 1):
                for j in range(subdivisions + 1):
                    x = -1 + j * step
                    z = -1 + i * step
                    vertices.append([x, face_y, z])

        # Generate faces for each side
        verts_per_face = (subdivisions + 1) ** 2

        for face_idx in range(6):
            offset = face_idx * verts_per_face
            for i in range(subdivisions):
                for j in range(subdivisions):
                    idx0 = offset + i * (subdivisions + 1) + j
                    idx1 = idx0 + 1
                    idx2 = idx0 + (subdivisions + 1)
                    idx3 = idx2 + 1

                    if face_idx % 2 == 0:
                        faces.append([idx0, idx1, idx2])
                        faces.append([idx1, idx3, idx2])
                    else:
                        faces.append([idx0, idx2, idx1])
                        faces.append([idx1, idx2, idx3])

        self.mesh = Mesh(vertices, faces)
