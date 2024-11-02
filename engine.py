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
        self.v0 = np.array([vertex0[0], vertex0[1], vertex0[2]])
        self.v1 = np.array([vertex1[0], vertex1[1], vertex1[2]])
        self.v2 = np.array([vertex2[0], vertex2[1], vertex2[2]])
        self.vertices = [self.v0, self.v1, self.v2]

    @property
    def center(self):
        return (self.v0 + self.v1 + self.v2) / 3

    def __str__(self):
        return f'Triangle(vertices={self.vertices}, center={self.center})'


# class CubeBuilder:
#     class Cube:
#         def __init__(self, center):
#             self.center = center
#             self.vertices = []
#             self.edges = []
#             self.translation_matrix = np.array([
#                 [1, 0, 0, center.x],
#                 [0, 1, 0, center.y],
#                 [0, 0, 1, center.z],
#                 [0, 0, 0, 1]])


class ObjectBuilder:
    """
    concrete builder for constructing a cube as an Obj
    """

    class Object:
        def __init__(self, center):
            self.center = np.array(center)
            self.triangles = []
            self.translation_matrix = np.array([
                [1, 0, 0, center[0]],
                [0, 1, 0, center[1]],
                [0, 0, 1, center[2]],
                [0, 0, 0, 1]])

    def build_new_object(self, center):
        self.obj = ObjectBuilder.Object(center)

    def create_triangle(self, vertex0, vertex1, vertex2, color):
        triangle = Triangle(vertex0, vertex1, vertex2)
        triangle.color = color
        self.obj.triangles.append(triangle)

    def define_hitbox(self):
        raise NotImplementedError

    def get_object(self):
        return self.obj


def construct_cube(builder, edge_length, center=(0, 0, 0), color=(255, 255, 255)):
    builder.build_new_object(center)
    half_size = edge_length / 2
    vertices = [
        (-half_size, -half_size, -half_size),
        (half_size, -half_size, -half_size),
        (half_size, half_size, -half_size),
        (-half_size, half_size, -half_size),
        (-half_size, -half_size, half_size),
        (half_size, -half_size, half_size),
        (half_size, half_size, half_size),
        (-half_size, half_size, half_size),
    ]
    builder.create_triangle(vertices[0], vertices[1], vertices[2], color)
    builder.create_triangle(vertices[0], vertices[2], vertices[3], color)
    builder.create_triangle(vertices[4], vertices[5], vertices[6], color)
    builder.create_triangle(vertices[4], vertices[6], vertices[7], color)
    builder.create_triangle(vertices[0], vertices[1], vertices[5], color)
    builder.create_triangle(vertices[0], vertices[5], vertices[4], color)
    builder.create_triangle(vertices[2], vertices[3], vertices[7], color)
    builder.create_triangle(vertices[2], vertices[7], vertices[6], color)
    builder.create_triangle(vertices[1], vertices[2], vertices[6], color)
    builder.create_triangle(vertices[1], vertices[6], vertices[5], color)
    builder.create_triangle(vertices[0], vertices[3], vertices[7], color)
    builder.create_triangle(vertices[0], vertices[7], vertices[4], color)
    return builder.get_object()


def construct_pyramid(builder, base_length, height, center=(0, 0, 0), color=(255, 255, 255)):
    builder.build_new_object(center)
    half_base = base_length / 2
    vertices = [
        (-half_base, -half_base, 0),
        (half_base, -half_base, 0),
        (half_base, half_base, 0),
        (-half_base, half_base, 0),
        (0, 0, height)  # apex of the pyramid
    ]
    # Base
    builder.create_triangle(vertices[0], vertices[1], vertices[2], color)
    builder.create_triangle(vertices[0], vertices[2], vertices[3], color)
    # Sides
    builder.create_triangle(vertices[0], vertices[1], vertices[4], color)
    builder.create_triangle(vertices[1], vertices[2], vertices[4], color)
    builder.create_triangle(vertices[2], vertices[3], vertices[4], color)
    builder.create_triangle(vertices[3], vertices[0], vertices[4], color)

    return builder.get_object()