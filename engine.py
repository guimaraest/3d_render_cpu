import math
import pygame
import numpy as np
from dataclasses import dataclass

@dataclass
class Vector:
    """
    easily manages 3d and 4d representations into a single vector
    """
    x: float = 0
    y: float = 0
    z: float = 0
    w: float = 1

    @property
    def vec3d(self):
        # 3d vector
        return np.array([self.x, self.y, self.z])

    @property
    def vec4d(self):
        # 4d vector (homogeneous coordinates)
        return np.array([self.x, self.y, self.z, self.w])

    def update(self, x: float, y: float, z: float):
        self.x = x
        self.y = y
        self.z = z


class Triangle:
    def __init__(self, vertex0, vertex1, vertex2):
        self.vertex0 = Vector(vertex0[0], vertex0[1], vertex0[2])
        self.vertex1 = Vector(vertex1[0], vertex1[1], vertex1[2])
        self.vertex2 = Vector(vertex2[0], vertex2[1], vertex2[2])
        self.vertices = (self.vertex0, self.vertex1, self.vertex2)

    @property
    def normal(self):
        """
        calculates cross product of arbitrary vectors in the plane to obtain the normal vector
        :return: normal_vector
        """
        A = self.vertex1.vec3d - self.vertex0.vec3d
        B = self.vertex2.vec3d - self.vertex0.vec3d
        normal = np.cross(A, B)
        m = np.linalg.norm(normal)
        return Vector(*(normal / m)) if m > 0 else Vector()

class Obj:
    """
    represents a 3D object defined by a center and a list of triangles
    """

    def __init__(self, center, triangles):
        self.center = np.array(center)
        self.triangles = triangles


class ObjBuilder:
    """
    abstract builder interface for constructing 3D objects
    """

    def set_center(self, center):
        raise NotImplementedError

    def add_plane(self, *args):
        raise NotImplementedError

    def calculate_hitbox(self):
        raise NotImplementedError

    def get_object(self):
        raise NotImplementedError


class ConcreteTriangularBuilder(ObjBuilder):
    """
    concrete builder for constructing a cube as an Obj
    """

    def __init__(self):
        self.obj = Obj(center=(0, 0, 0), triangles=[])

    def set_center(self, center):
        self.obj.center = np.array(center)

    def add_plane(self, vertex0, vertex1, vertex2):
        triangle = Triangle(vertex0, vertex1, vertex2)
        self.obj.triangles.append(triangle)

    def get_object(self):
        return self.obj

def construct_cube(builder: ObjBuilder, center=(0, 0, 0)):
    builder.set_center(center)
    half_size = 10
    vertices = [
        (-half_size, -half_size, -half_size),
        ( half_size, -half_size, -half_size),
        ( half_size,  half_size, -half_size),
        (-half_size,  half_size, -half_size),
        (-half_size, -half_size,  half_size),
        ( half_size, -half_size,  half_size),
        ( half_size,  half_size,  half_size),
        (-half_size,  half_size,  half_size),
    ]
    builder.add_plane(vertices[0], vertices[1], vertices[2])
    builder.add_plane(vertices[0], vertices[2], vertices[3])
    builder.add_plane(vertices[4], vertices[5], vertices[6])
    builder.add_plane(vertices[4], vertices[6], vertices[7])
    builder.add_plane(vertices[0], vertices[1], vertices[5])
    builder.add_plane(vertices[0], vertices[5], vertices[4])
    builder.add_plane(vertices[2], vertices[3], vertices[7])
    builder.add_plane(vertices[2], vertices[7], vertices[6])
    builder.add_plane(vertices[1], vertices[2], vertices[6])
    builder.add_plane(vertices[1], vertices[6], vertices[5])
    builder.add_plane(vertices[0], vertices[3], vertices[7])
    builder.add_plane(vertices[0], vertices[7], vertices[4])
    return builder.get_object()
