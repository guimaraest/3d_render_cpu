import math
import pygame
import numpy as np
import engine
from engine import Vector

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
GRAY_COLOR = (70, 70, 70)
OCEAN_COLOR = (67, 188, 205)
PURPLE_COLOR = (102, 46, 155)
BLACK_COLOR = (20, 18, 4)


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
    def pos(self):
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
    def __init__(self, fov, screen_width, screen_height):
        # TODO: pass screen, better culling, clipping, refactoring triangle rendering, textures
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.aspect = screen_width / screen_height
        self.camera = Camera(0, 0, 0, 0, 0)
        self.fov = fov
        self.far = 1000
        self.near = 0.1
        self.proj_matrix = self.calculate_projection_matrix()
        self.view_matrix = self.calculate_view_matrix()

    def calculate_projection_matrix(self):
        '''
        updates the projection matrix using the current field of view, aspect ratio, near, and far planes

        :return: projection matrix
        '''

        f = 0.5 / np.tan(np.radians(self.fov) / 2)

        return np.array([
            [f / self.aspect, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (self.far + self.near) / (self.near - self.far),
             (2 * self.far * self.near) / (self.near - self.far)],
            [0, 0, -1, 0]
        ])

    def calculate_view_matrix(self):
        """
        calculates rotation and translation matrices for homogeneous coordinates

        :return: None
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

    def view_space_transform(self, vertex):
        """
        view space transform
        :param vertex: world space vertex
        :return: view space vertex
        """
        return engine.Vector(*(self.view_matrix @ vertex.vec4d))

    def cull(self, vertex):
        """
        placeholder culling
        culls vertices behind the camera
        :param vertex: view space vertex
        :return: will be rendered boolean
        """
        if vertex.z < 0:
            return True
        return False

    def screen_project(self, vertex):
        projected = vertex.vec4d @ self.proj_matrix
        if projected[3] != 0:
            projected = projected / projected[3]
        else:
            raise ZeroDivisionError

        screen_x = (projected[0] + 1) * (self.screen_width / 2)
        screen_y = (1 - projected[1]) * (self.screen_height / 2)

        return screen_x, screen_y

    def draw(self, point, surface):
        if point.is_on_screen:
            pygame.draw.circle(surface, GRAY_COLOR, point.screen_coords, 3)

    def render_triangle(self, triangle, surf):
        """
        Renders a filled triangle from 3D to 2D screen space and draws it on the given surface.
        Also draws the normal of the triangle.

        :param triangle: A Triangle object containing 3 vertices.
        :param surf: The surface to draw on (e.g., screen).
        """
        # Transform vertices into view space
        view_vertices = [self.view_space_transform(vertex) for vertex in triangle.vertices]

        # Cull the triangle if any vertex is outside the view frustum
        for vertex in view_vertices:
            if not self.cull(vertex):
                return

        # Project the vertices to 2D screen space
        screen_vertices = [self.screen_project(vertex) for vertex in view_vertices]

        # Draw the filled triangle
        pygame.draw.polygon(surf, (0, 0, 0), screen_vertices)

        # Optionally, draw the wireframe
        pygame.draw.line(surf, (255, 255, 255), screen_vertices[0], screen_vertices[1], 5)
        pygame.draw.line(surf, (255, 255, 255), screen_vertices[1], screen_vertices[2], 5)
        pygame.draw.line(surf, (255, 255, 255), screen_vertices[0], screen_vertices[2], 5)


