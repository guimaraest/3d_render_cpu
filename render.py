import math
import pygame
import numpy as np

import engine

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
GRAY_COLOR = (70, 70, 70)
OCEAN_COLOR = (67, 188, 205)
PURPLE_COLOR = (102, 46, 155)
BLACK_COLOR = (20, 18, 4)


def calculate_triangle_normal(vertices):
    """
    calculate the normal vector of a triangle defined by three vertices.

    :param vertices: a list or array of three vertices, where each vertex is a 3D point (x, y, z).
    :return: a normalized normal vector.
    """
    v0, v1, v2 = map(np.array, vertices)  # convert vertices to numpy arrays

    # calculate the edges
    edge1 = v1 - v0
    edge2 = v2 - v0

    # calculate the normal using the cross product
    normal = np.cross(edge1, edge2)

    # return the normalized normal vector
    return normal / np.linalg.norm(normal) if np.linalg.norm(normal) != 0 else normal


class Camera:
    # calculate view space, culling and rendering
    def __init__(self, x=0, y=0, z=0, yaw=0, pitch=0, roll=0):
        self.x = x
        self.y = y
        self.z = z
        self.yaw = yaw
        self.pitch = pitch
        self.roll = roll

    @property
    def center(self):
        return np.array([self.x, self.y, self.z, 1])

    def calculate_view_matrix(self):
        """
        calculates rotation and translation matrices for homogeneous coordinates

        :return: None
        """

        ryaw = math.radians(self.yaw)
        rpitch = math.radians(self.pitch)
        self.rotation_matrix = np.array(
            [[math.cos(ryaw), math.sin(ryaw) * math.sin(rpitch), -math.sin(ryaw) * math.cos(rpitch), 0],
             [0, math.cos(rpitch), math.sin(rpitch), 0],
             [-math.sin(ryaw), math.cos(ryaw) * math.sin(rpitch), -math.cos(ryaw) * math.cos(rpitch), 0],
             [0, 0, 0, 1]])

        self.translation_matrix = np.array(
            [[1, 0, 0, self.x],
             [0, 1, 0, self.y],
             [0, 0, 1, self.z],
             [0, 0, 0, 1]])

        return np.linalg.inv(self.translation_matrix @ self.rotation_matrix)


class Render:
    def __init__(self, fov, screen_surf, screen_width, screen_height):
        # TODO: better culling, clipping, textures
        self.screen_surf = screen_surf
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.camera = Camera(0, 0, 0, 0, 0)
        self.fov = fov
        self.far = 1000
        self.near = 0.5
        self.proj_matrix = self.calculate_projection_matrix()
        self.view_matrix = self.calculate_view_matrix()
        self.scene_triangles = []

    def calculate_projection_matrix(self):
        """
        calculates the projection matrix using the current field of view, aspect ratio, near, and far values
        :return: 4x4 projection matrix
        """

        f = 1 / np.tan(np.radians(self.fov) / 2)
        a = self.screen_width / self.screen_height

        return np.array([
            [f / a, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (self.far + self.near) / (self.near - self.far),
             (2 * self.far * self.near) / (self.near - self.far)],
            [0, 0, -1, 0]
        ])

    def calculate_view_matrix(self):
        """
        calculates view matrix using rotation and translation matrices
        :return: 4x4 view matrix
        """

        radians_yaw = math.radians(self.camera.yaw)
        radians_pitch = math.radians(-self.camera.pitch)
        rotation_matrix = np.array(
            [[math.cos(radians_yaw), math.sin(radians_yaw) * math.sin(radians_pitch),
              -math.sin(radians_yaw) * math.cos(radians_pitch), 0],
             [0, math.cos(radians_pitch), math.sin(radians_pitch), 0],
             [-math.sin(radians_yaw), math.cos(radians_yaw) * math.sin(radians_pitch),
              -math.cos(radians_yaw) * math.cos(radians_pitch), 0],
             [0, 0, 0, 1]])

        translation_matrix = np.array(
            [[1, 0, 0, self.camera.x],
             [0, 1, 0, self.camera.y],
             [0, 0, 1, self.camera.z],
             [0, 0, 0, 1]])

        return np.linalg.inv(translation_matrix @ rotation_matrix)

    def update(self):
        self.view_matrix = self.calculate_view_matrix()

    def screen_project(self, vertex):
        view_vertex = np.append(vertex, 1) @ self.proj_matrix
        if view_vertex[3] != 0:
            projected = view_vertex / view_vertex[3]
        else:
            raise ZeroDivisionError

        screen_x = (projected[0] + 1) * (self.screen_width / 2)
        screen_y = (1 - projected[1]) * (self.screen_height / 2)

        return screen_x, screen_y

    def render_object(self, obj):
        world_matrix = self.view_matrix @ obj.object_matrix

        for triangle in obj.triangles:
            transformed_triangle = engine.Triangle(
                world_matrix @ np.append(triangle.v0, 1),
                world_matrix @ np.append(triangle.v1, 1),
                world_matrix @ np.append(triangle.v2, 1)
            )
            transformed_triangle.color = np.array(triangle.color)
            self.scene_triangles.append(transformed_triangle)

    def render_no_backface_object(self, obj):
        world_matrix = self.view_matrix @ obj.object_matrix

        for triangle in obj.triangles:
            transformed_v0 = world_matrix @ np.append(triangle.v0, 1)
            transformed_v1 = world_matrix @ np.append(triangle.v1, 1)
            transformed_v2 = world_matrix @ np.append(triangle.v2, 1)

            # Calculate the triangle normal
            edge1 = transformed_v1 - transformed_v0
            edge2 = transformed_v2 - transformed_v0
            normal = np.cross(edge1[:3], edge2[:3])  # only use the x, y, z components

            # Check if the triangle is facing the camera
            camera_vector = -transformed_v0[:3]  # vector from triangle to camera (assuming camera is at origin)
            if np.dot(normal, camera_vector) > 0:  # backface culling check
                continue  # Skip rendering this triangle if it’s facing away

            # Add the transformed triangle to the scene
            transformed_triangle = engine.Triangle(transformed_v0, transformed_v1, transformed_v2)
            transformed_triangle.color = np.array(triangle.color)
            self.scene_triangles.append(transformed_triangle)

    def render_scene(self):
        self.scene_triangles.sort(key=lambda tri: (tri.v0[2] + tri.v1[2] + tri.v2[2]) / 3)

        for triangle in self.scene_triangles:
            self.render_triangle(triangle)
        self.scene_triangles.clear()

    def render_triangle(self, triangle):
        """
        renders triangle
        :param triangle: triangle data
        """
        for v in triangle.vertices:
            if v[2] >= 1:
                return

        screen_vertices = [self.screen_project(vertex) for vertex in triangle.vertices]

        # filled triangle
        pygame.draw.polygon(self.screen_surf, triangle.color, screen_vertices)
        print(triangle.color)
        # wireframe
        pygame.draw.line(self.screen_surf, triangle.color*0.8, screen_vertices[0], screen_vertices[1], 5)
        pygame.draw.line(self.screen_surf, triangle.color*0.8, screen_vertices[1], screen_vertices[2], 5)
        pygame.draw.line(self.screen_surf, triangle.color*0.8, screen_vertices[0], screen_vertices[2], 5)
