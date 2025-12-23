from OpenGL.GL import *
import numpy as np
from utils.mesh import Mesh


class BaseShape:
    def __init__(self, name, color=(0.7, 0.7, 0.7)):
        self.name = name
        self.color = color
        self.position = np.array([0.0, 0.0, 0.0])
        self.rotation = np.array([0.0, 0.0, 0.0])
        self.scale = np.array([1.0, 1.0, 1.0])
        self.mesh = None
        self.selected = False

    def create_mesh(self):
        raise NotImplementedError("Subclasses must implement create_mesh")

    def render(self):
        glPushMatrix()

        glTranslatef(*self.position)
        glRotatef(self.rotation[0], 1, 0, 0)
        glRotatef(self.rotation[1], 0, 1, 0)
        glRotatef(self.rotation[2], 0, 0, 1)
        glScalef(*self.scale)

        if self.selected:
            glColor3f(1.0, 0.8, 0.3)
        else:
            glColor3f(*self.color)

        if self.mesh:
            # Render solid faces
            glEnable(GL_POLYGON_OFFSET_FILL)
            glPolygonOffset(1.0, 1.0)
            glBegin(GL_TRIANGLES)
            for face in self.mesh.faces:
                for vertex_idx in face:
                    normal = self.mesh.calculate_vertex_normal(vertex_idx)
                    glNormal3fv(normal)
                    glVertex3fv(self.mesh.vertices[vertex_idx])
            glEnd()
            glDisable(GL_POLYGON_OFFSET_FILL)

            # Render wireframe edges for distinction
            glDisable(GL_LIGHTING)
            glColor3f(0.1, 0.1, 0.1)
            glLineWidth(1.5)
            glBegin(GL_LINES)
            for face in self.mesh.faces:
                for i in range(3):
                    glVertex3fv(self.mesh.vertices[face[i]])
                    glVertex3fv(self.mesh.vertices[face[(i + 1) % 3]])
            glEnd()
            glLineWidth(1.0)
            glEnable(GL_LIGHTING)

        glPopMatrix()

    def get_center(self):
        return self.position.copy()

    def set_position(self, pos):
        self.position = np.array(pos)

    def set_rotation(self, rot):
        self.rotation = np.array(rot)

    def set_scale(self, scl):
        self.scale = np.array(scl)
