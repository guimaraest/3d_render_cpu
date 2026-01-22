import math
import numpy as np
import pygame as pg

from constants import *

class Text:
    def __init__(self, string=DEFAULT_TEXT_STRING, font_size=DEFAULT_FONT_SIZE, color=DEFAULT_TEXT_COLOR, topleft_pos=DEFAULT_TEXT_TOPLEFT, change_center=DEFAULT_TEXT_CHANGE_CENTER):
        self.font_size = font_size
        self.color = color
        self.string = string
        try:
            self.font = pg.font.Font('assets/Outfit-Light.ttf', self.font_size)
        except (FileNotFoundError, pg.error):
            self.font = pg.font.SysFont(None, self.font_size)
        self.surf = self.font.render(self.string, True, self.color)
        if change_center:
            self.rect = self.surf.get_rect(topleft=(topleft_pos))
        elif not change_center:
            self.rect = self.surf.get_rect()

    def update_text_str(self, string):
        self.surf = self.font.render(string, True, self.color)

    def text_blit(self, base_surface):
        base_surface.blit(self.surf, self.rect.topleft)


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


class ObjectScaffold:
    """
    concrete builder for constructing a cube as an Obj
    """

    class Object:
        def __init__(self, center):
            self.center = np.array(center)
            self.triangles = []
            self.object_matrix = np.array([
                [1, 0, 0, center[0]],
                [0, 1, 0, center[1]],
                [0, 0, 1, center[2]],
                [0, 0, 0, 1]])
            self.hitbox = None
            self.half_extents = None

        def update_center(self, center):
            self.center = np.array(center)
            self.object_matrix = np.array([
                [1, 0, 0, center[0]],
                [0, 1, 0, center[1]],
                [0, 0, 1, center[2]],
                [0, 0, 0, 1]])
            if self.hitbox is not None:
                self.hitbox = np.array(
                    [-self.half_extents + self.center, self.half_extents + self.center])
                
    def build_new_object(self, center):
        self.obj = ObjectScaffold.Object(center)

    def create_triangle(self, vertex0, vertex1, vertex2, color):
        triangle = Triangle(vertex0, vertex1, vertex2)
        triangle.color = color
        self.obj.triangles.append(triangle)

    def define_hitbox(self, half_extents):
        self.obj.half_extents = np.array(half_extents)
        self.obj.hitbox = np.array(
            [-self.obj.half_extents + self.obj.center, self.obj.half_extents + self.obj.center])

    def get_object(self):
        return self.obj


class ObjectConstructor:
    @staticmethod
    def construct_cube(builder, edge_length, center=DEFAULT_CENTER, color=DEFAULT_COLOR):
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

    @staticmethod   
    def construct_pyramid(builder, base_length, height, center=DEFAULT_CENTER, color=DEFAULT_COLOR):
        builder.build_new_object(center)
        half_base = base_length / 2
        vertices = [
            (-half_base, -half_base, 0),
            (half_base, -half_base, 0),
            (half_base, half_base, 0),
            (-half_base, half_base, 0),
            (0, 0, height)
        ]
        # base
        builder.create_triangle(vertices[0], vertices[1], vertices[2], color)
        builder.create_triangle(vertices[0], vertices[2], vertices[3], color)
        # sides
        builder.create_triangle(vertices[0], vertices[1], vertices[4], color)
        builder.create_triangle(vertices[1], vertices[2], vertices[4], color)
        builder.create_triangle(vertices[2], vertices[3], vertices[4], color)
        builder.create_triangle(vertices[3], vertices[0], vertices[4], color)

        return builder.get_object()

    @staticmethod
    def construct_icosahedron(builder, edge_length, center=DEFAULT_CENTER, color=DEFAULT_COLOR):
        builder.build_new_object(center)
        # calculate the necessary factors
        phi = (1 + math.sqrt(5)) / 2  # golden ratio
        a = edge_length / (2 * phi)  # scaled down for a proper size
        b = edge_length / 2

        # define the 12 vertices of the icosahedron
        vertices = [
            (-a, b, 0), (a, b, 0), (-a, -b, 0), (a, -b, 0),  # Four around the "equator"
            (0, -a, b), (0, a, b), (0, -a, -b), (0, a, -b),  # Four around the "vertical"
            (b, 0, -a), (b, 0, a), (-b, 0, -a), (-b, 0, a)  # Four around the "horizontal"
        ]

        # define the 20 triangular faces of the icosahedron
        faces = [
            (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
            (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
            (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
            (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)
        ]

        # create each triangular face
        for face in faces:
            v1, v2, v3 = [vertices[i] for i in face]
            builder.create_triangle(v1, v2, v3, color)

        return builder.get_object()

    @staticmethod
    def construct_from_obj_file(builder, file_path, center=DEFAULT_CENTER, color=DEFAULT_COLOR):
        builder.build_new_object(center)
        vertices = []
        faces = []

        with open(file_path, 'r') as file:
            for line in file:
                if line.startswith('v '):  # Vertex line
                    parts = line.strip().split()
                    vertex = tuple(map(float, parts[1:4]))  # Take x, y, z coordinates
                    vertices.append(vertex)
                elif line.startswith('f '):  # Face line
                    parts = line.strip().split()
                    face = [int(idx.split('/')[0]) - 1 for idx in parts[1:]]  # Take vertex indices
                    faces.append(face)

        for face in faces:
            # create triangles from the face
            for i in range(1, len(face) - 1):
                builder.create_triangle(vertices[face[0]], vertices[face[i]], vertices[face[i + 1]], color)

        return builder.get_object()


def collide(object1, object2):
    box1 = object1.hitbox
    box2 = object2.hitbox
    return np.all(box1[1] > box2[0]) and np.all(box2[1] > box1[0])