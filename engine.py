import math
import pygame
import numpy as np
from dataclasses import dataclass


class Vertex:
    """
    represents a 3D vertex with local coordinates
    supports homogeneous coordinates and updating position
    """

    def __init__(self, x: float, y: float, z: float, w: float=1):
        self.homogeneous_vector = np.array([x, y, z, w])

    @property
    def x(self):
        return self.vector[0]

    @property
    def y(self):
        return self.vector[1]

    @property
    def z(self):
        return self.vector[2]

    @property
    def vector(self):
        return self.homogeneous_vector[:3]

    def update(self, x: float, y: float, z: float, w: float):
        self.homogeneous_vector = np.array([x, y, z, w])


@dataclass
class Point:
    x: float
    y: float
    z: float
    w: float = 1

    @property
    def vector(self):
        # vector
        return np.array([self.x, self.y, self.z])

    @property
    def homogeneous_vector(self):
        # homogeneous coordinates
        return np.array([self.x, self.y, self.z, self.w])

    def update(self, x: float, y: float, z: float):
        self.x = x
        self.y = y
        self.z = z


class Triangle:
    def __init__(self, vertex0, vertex1, vertex2):
        self.vertex0 = Vertex(vertex0[0], vertex0[1], vertex0[2])
        self.vertex1 = Vertex(vertex1[0], vertex1[1], vertex1[2])
        self.vertex2 = Vertex(vertex2[0], vertex2[1], vertex2[2])
        self.vertices = (self.vertex0, self.vertex1, self.vertex2)
        self.normal_vector = self.calculate_normal()

    def calculate_normal(self):
        """
        calculates cross product of arbitrary vectors in the plane to obtain the normal vector
        :return: normal_vector
        """
        A_vector = self.vertex1.vector - self.vertex0.vector
        B_vector = self.vertex2.vector - self.vertex0.vector
        return np.cross(A_vector, B_vector)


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
