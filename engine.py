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


class SolidConstructor:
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
            (0, 0, height)  # apex of the pyramid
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
        phi = GOLDEN_RATIO  # golden ratio
        a = edge_length / (2 * phi)  # scaled down for a proper size
        b = edge_length / 2

        # define the 12 vertices of the icosahedron
        vertices = [
            (-a, b, 0), (a, b, 0), (-a, -b, 0), (a, -b, 0),  # four around the "equator"
            (0, -a, b), (0, a, b), (0, -a, -b), (0, a, -b),  # four around the "vertical"
            (b, 0, -a), (b, 0, a), (-b, 0, -a), (-b, 0, a)  # four around the "horizontal"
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


class Render:
    def __init__(self, fov, screen_surf, screen_width, screen_height):
        # TODO: pass screen, better culling, clipping, refactoring triangle rendering, textures
        self.screen_surf = screen_surf
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.camera = Camera(0, 0, 0, 0, 0)
        self.fov = fov
        self.far = FAR_PLANE
        self.near = NEAR_PLANE
        self.proj_matrix = self.calculate_projection_matrix()
        self.view_matrix = self.calculate_view_matrix()
        self.scene_triangles = []
        #     gpt
        self.num_buckets = NUM_BUCKETS
        self.depth_range = DEPTH_RANGE
        self.buckets = [[] for _ in range(self.num_buckets)]

    def calculate_projection_matrix(self):
        """
        calculates the projection matrix using the current field of view, aspect ratio, near, and far values
        :return: 4x4 projection matrix
        """

        f = PROJECTION_FOV_FACTOR / np.tan(np.radians(self.fov) / 2)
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
        world_matrix = self.view_matrix @ obj.translation_matrix

        for triangle in obj.triangles:
            transformed_triangle = Triangle(
                world_matrix @ np.append(triangle.v0, 1),
                world_matrix @ np.append(triangle.v1, 1),
                world_matrix @ np.append(triangle.v2, 1)
            )
            transformed_triangle.color = triangle.color
            self.scene_triangles.append(transformed_triangle)

    def assign_to_buckets(self, triangles):
        bucket_size = self.depth_range / self.num_buckets

        for triangle in triangles:
            avg_z = (triangle.v0[2] + triangle.v1[2] + triangle.v2[2]) / 3

            # Adjust for near plane offset so buckets cover the entire depth range
            bucket_index = int((avg_z - self.near) / bucket_size)
            bucket_index = max(0, min(self.num_buckets - 1, bucket_index))  # Clamp index to valid range

            self.buckets[bucket_index].append(triangle)

    def render_scene(self):
        # Sort and render triangles from farthest to nearest
        self.assign_to_buckets(self.scene_triangles)

        for bucket in reversed(self.buckets):
            for triangle in bucket:
                self.render_triangle(triangle)

        self.scene_triangles.clear()
        self.buckets = [[] for _ in range(self.num_buckets)]

    def render_triangle(self, triangle):
        """
        renders triangle
        :param triangle: triangle data
        """
        for v in triangle.vertices:
            if v[2] >= 0:
                return

        screen_vertices = [self.screen_project(vertex) for vertex in triangle.vertices]

        # filled triangle
        pg.draw.polygon(self.screen_surf, triangle.color, screen_vertices)

        # wireframe
        pg.draw.line(self.screen_surf, (0, 0, 0), screen_vertices[0], screen_vertices[1], WIREFRAME_LINE_WIDTH)
        pg.draw.line(self.screen_surf, (0, 0, 0), screen_vertices[1], screen_vertices[2], WIREFRAME_LINE_WIDTH)
        pg.draw.line(self.screen_surf, (0, 0, 0), screen_vertices[0], screen_vertices[2], WIREFRAME_LINE_WIDTH)


class Engine:
    def __init__(self, fov=FOV, fixed_width=FIXED_WIDTH, fixed_height=FIXED_HEIGHT):
        self.scene_objects = []
        #     pygame setup
        pg.init()

        self.clock = pg.time.Clock()
        self.base_surface = pg.Surface((fixed_width, fixed_height))
        pg.mouse.set_visible(False)

        self.render = Render(fov, self.base_surface, fixed_width, fixed_height)
        self.builder = ObjectBuilder()

        info = pg.display.Info()
        self.screen_width = info.current_w
        self.screen_height = info.current_h

        self.fullscreen = False
        self.screen = pg.display.set_mode(DEFAULT_SCREEN_SIZE)

        #     f3 menu
        self.pos_text = Text(DEBUG_POS_TEXT, color=PURPLE_COLOR, topleft_pos=DEBUG_POS_TEXT_POS, font_size=DEBUG_FONT_SIZE)
        self.angles_text = Text(DEBUG_ANGLES_TEXT, color=PURPLE_COLOR, topleft_pos=DEBUG_ANGLES_TEXT_POS, font_size=DEBUG_FONT_SIZE)
        self.mspt_text = Text(DEBUG_MSPT_TEXT, color=PURPLE_COLOR, topleft_pos=DEBUG_MSPT_TEXT_POS, font_size=DEBUG_FONT_SIZE)

    def update(self):
        for obj in self.scene_objects:
            self.render.render_object(obj)
        self.render.render_scene()
