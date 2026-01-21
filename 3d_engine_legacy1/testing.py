import math
import pygame
import sys

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
GRAY_COLOR = (70, 70, 70)

FOV = 90


class Point:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.coords = (self.x, self.y, self.z)
        self.x_p = x / (z * x_fov)
        self.y_p = y / (z * y_fov)
        self.screen_x = (self.x_p + 1) * (FIXED_WIDTH / 2)
        self.screen_y = (-self.y_p + 1) * (FIXED_HEIGHT / 2)
        self.screen_coords = (self.screen_x, self.screen_y)

    def __str__(self):
        return f'-{self.coords}-'

    def __repr__(self):
        return self.__str__()

    def update_point(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.coords = (self.x, self.y, self.z)
        self.x_p = x / (z * x_fov)
        self.y_p = y / (z * y_fov)
        self.screen_x = (self.x_p + 1) * (FIXED_WIDTH / 2)
        self.screen_y = (-self.y_p + 1) * (FIXED_HEIGHT / 2)
        self.screen_coords = (self.screen_x, self.screen_y)

    def draw(self, surface):
        pygame.draw.circle(surface, GRAY_COLOR, self.screen_coords, 5)


class Vertex:
    def __init__(self, x_orientation, y_orientation, z_orientation, center, edge_length, x_axis_rotation=0,
                 y_axis_rotation=0,
                 z_axis_rotation=0):
        self.cube_center = center
        self.edge_length = edge_length
        self.x_orientation = x_orientation
        self.y_orientation = y_orientation
        self.z_orientation = z_orientation
        self.x_axis_rotation = x_axis_rotation
        self.y_axis_rotation = y_axis_rotation
        self.z_axis_rotation = z_axis_rotation
        if self.z_axis_rotation:
            self.x_increment = self.x_orientation * (
                        (self.edge_length * math.sqrt(2)) * math.cos(math.radians(self.x_axis_rotation + (45*self.x_orientation))))
            self.y_increment = self.y_orientation * (
                        (self.edge_length * math.sqrt(2)) * math.sin(math.radians(self.y_axis_rotation + (45*self.y_orientation))))
            self.z_increment = self.z_orientation * self.edge_length
        self.x_increment = self.x_orientation * self.edge_length
        self.y_increment = self.y_orientation * self.edge_length
        self.z_increment = self.z_orientation * self.edge_length
        self.x = self.x_increment + self.cube_center[0]
        self.y = self.y_increment + self.cube_center[1]
        self.z = self.z_increment + self.cube_center[2]
        self.Point = Point(self.x, self.y, self.z)

    def update_vertex(self, center):
        self.cube_center = center
        if self.z_axis_rotation:
            self.x_increment = self.x_orientation * (
                    (self.edge_length * math.sqrt(2)) * math.cos(
                math.radians(self.x_axis_rotation + (45 * self.x_orientation))))
            self.y_increment = self.y_orientation * (
                    (self.edge_length * math.sqrt(2)) * math.sin(
                math.radians(self.y_axis_rotation + (45 * self.y_orientation))))
            self.z_increment = self.z_orientation * self.edge_length
        self.x_increment = self.x_orientation * self.edge_length
        self.y_increment = self.y_orientation * self.edge_length
        self.z_increment = self.z_orientation * self.edge_length
        self.x = self.x_increment + self.cube_center[0]
        self.y = self.y_increment + self.cube_center[1]
        self.z = self.z_increment + self.cube_center[2]
        self.Point.update_point(self.x, self.y, self.z)

    def draw(self, surface):
        self.Point.draw(surface)


class Cube:
    def __init__(self, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0, y_axis_rotation=0,
                 z_axis_rotation=0):
        self.color = color
        self.x_axis_rotation = x_axis_rotation
        self.y_axis_rotation = y_axis_rotation
        self.z_axis_rotation = z_axis_rotation
        self.edge_length = edge_length
        self.x = center[0]
        self.y = center[1]
        self.z = center[2]
        self.Vertex = Vertex
        self.vertices = [
            self.Vertex(x, y, z, (self.x, self.y, self.z), self.edge_length, self.x_axis_rotation, self.y_axis_rotation,
                        self.z_axis_rotation)
            for x in (-1, 1)
            for y in (-1, 1)
            for z in (-1, 1)
        ]

        self.edges = [
            (vertex1, vertex2)
            for i, vertex1 in enumerate(self.vertices)
            for vertex2 in self.vertices[i + 1:]
            if sum(
                (vertex1.x == vertex2.x,
                 vertex1.y == vertex2.y,
                 vertex1.z == vertex2.z)
            ) >= 2
        ]

        print(self.edges)

    def update_cube(self):
        if keys[pygame.K_RIGHT]:
            self.x += 1
        if keys[pygame.K_LEFT]:
            self.x -= 1
        if keys[pygame.K_UP]:
            self.y += 1
        if keys[pygame.K_DOWN]:
            self.y -= 1
        if keys[pygame.K_b]:
            self.z += 1
        if keys[pygame.K_n]:
            self.z -= 1

        self.update_all()

    def update_all(self):
        for vertex in self.vertices:
            vertex.update_vertex((self.x, self.y, self.z))

    def draw_all_points(self, surface):
        for vertex in self.vertices:
            vertex.draw(surface)

    def draw_all_edges(self, surface):
        for edge in self.edges:
            pygame.draw.line(surface, self.color, edge[0].Point.screen_coords, edge[1].Point.screen_coords, 8)


def fov_conversion(fov, screen_width, screen_height):
    x_fov = math.tan(math.radians(fov / 2))
    y_fov = math.atan(math.tan(math.radians(fov) / 2) / (screen_width / screen_height))
    near = 1 / x_fov
    return x_fov, y_fov, near


# dode to setup pygame window and loop
pygame.init()
clock = pygame.time.Clock()

FIXED_WIDTH, FIXED_HEIGHT = 1600, 900
base_surface = pygame.Surface((FIXED_WIDTH, FIXED_HEIGHT))

info = pygame.display.Info()
screen_width = info.current_w
screen_height = info.current_h

fullscreen = False
screen = pygame.display.set_mode((800, 450))

window = True

# fov

x_fov, y_fov, near = fov_conversion(FOV, FIXED_WIDTH, FIXED_HEIGHT)

# defines points for a cube

cube1 = Cube(10, (0, 0, 80), GRAY_COLOR, 0, 0, 0)

# print(f'fov: {FOV}, fov tan: {x_fov} {y_fov}, near: {near}')

while window:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            window = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                window = False
            if event.key == pygame.K_F11:
                fullscreen = not fullscreen
                if fullscreen:
                    screen = pygame.display.set_mode((screen_width, screen_height), pygame.FULLSCREEN)
                else:
                    screen = pygame.display.set_mode((800, 450))
    base_surface.fill(WHITE_COLOR)

    keys = pygame.key.get_pressed()

    cube1.update_cube()
    cube1.draw_all_edges(base_surface)
    cube1.draw_all_points(base_surface)

    if fullscreen:
        scaled_surface = pygame.transform.scale(base_surface, (screen_width, screen_height))
        screen.blit(scaled_surface, (0, 0))
    else:
        scaled_surface = pygame.transform.scale(base_surface, (800, 450))
        screen.blit(scaled_surface, (0, 0))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
