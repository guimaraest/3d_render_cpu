import math
import pygame
import sys
import numpy as np

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
GRAY_COLOR = (70, 70, 70)
FIXED_WIDTH, FIXED_HEIGHT = 1600, 900
FOV = 90
def projection_coefficient(fov, screen_width, screen_height):
    x_projection_coefficient = math.tan(math.radians(fov / 2))
    y_projection_coefficient = math.atan(math.tan(math.radians(fov) / 2) / (screen_width / screen_height))
    near_plane_z = 1 / x_projection_coefficient
    far_plane_z = 100
    return x_projection_coefficient, y_projection_coefficient, near_plane_z
x_projection_coefficient, y_projection_coefficient, near = projection_coefficient(FOV, FIXED_WIDTH, FIXED_HEIGHT)
# This class will have methods that convert 3d coordinates to 2d points in the screen
class Render:
    def project(self):
        pass

    def blit(self):
        pass


class Camera:
    def __init__(self, fov, x, y, z, yaw, pitch):
        self.fov = fov
        self.x = x
        self.y = y
        self.z = z
        self.yaw = yaw
        self.pitch = pitch

    def rotate_camera(self):
        dx, dy = pygame.mouse.get_rel()
        self.yaw += dx/ 4
        self.pitch += dy/4

    def move_camera(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_b]:
            self.yaw += 2
        if keys[pygame.K_f]:
            self.x -= math.sin(math.radians(90 + self.yaw%360))
            self.z -= math.cos(math.radians(90 + self.yaw%360))
        if keys[pygame.K_a]:
            self.x += math.sin(math.radians(90 + self.yaw%360))
            self.z += math.cos(math.radians(90 + self.yaw%360))
        if keys[pygame.K_w]:
            self.x -= math.sin(math.radians(self.yaw%360))
            self.z -= math.cos(math.radians(self.yaw%360))
        if keys[pygame.K_s]:
            self.x += math.sin(math.radians(self.yaw%360))
            self.z += math.cos(math.radians(self.yaw%360))
        if keys[pygame.K_SPACE]:
            self.y -= 1
        if keys[pygame.K_LSHIFT]:
            self.y += 1

    def viewing_frustum(self):
        pass

    def matrix_update(self):
        ryaw = math.radians(self.yaw%360)
        rpitch = math.radians(self.pitch%360)
        self.rotation_matrix = np.array(  # 4x4
            [[math.cos(ryaw), math.sin(ryaw) * math.sin(rpitch), math.sin(ryaw) * math.cos(rpitch), 0],
             [0, math.cos(rpitch), -math.sin(rpitch), 0],
             [-math.sin(ryaw), math.cos(ryaw) * math.sin(rpitch), math.cos(ryaw) * math.cos(rpitch), 0],
             [0, 0, 0, 1]])

        self.translation_matrix = np.array(
            [[1, 0, 0, -self.x],
             [0, 1, 0, -self.y],
             [0, 0, 1, -self.z],
             [0, 0, 0, 1]])

        self.matrix = np.linalg.inv(self.rotation_matrix) @ self.translation_matrix

camera1 = Camera(90, 0, 0, 100, 10, 0)
camera1.matrix_update()

class Point:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.coords = np.array([x, y, z, 1])
        self.camera_test_coords = camera1.matrix @ self.coords
        print(self.coords)
        print(self.camera_test_coords)
        self.x_p = self.camera_test_coords[0] / (self.camera_test_coords[2] * x_projection_coefficient)
        self.y_p = self.camera_test_coords[1] / (self.camera_test_coords[2] * y_projection_coefficient)
        self.screen_x = (self.x_p + 1) * (FIXED_WIDTH / 2)
        self.screen_y = (-self.y_p + 1) * (FIXED_HEIGHT / 2)
        self.screen_coords = (self.screen_x, self.screen_y)

    def __str__(self):
        return f'-{self.coords}-'

    def __repr__(self):
        return self.__str__()

    def update_rotation_point(self):
        self.coords = np.array([self.x, self.x, self.x, 1])
        self.camera_test_coords = camera1.matrix @ self.coords
        self.x_p = self.camera_test_coords[0] / (self.camera_test_coords[2] * x_projection_coefficient)
        self.y_p = self.camera_test_coords[1] / (self.camera_test_coords[2] * y_projection_coefficient)
        self.screen_x = (self.x_p + 1) * (FIXED_WIDTH / 2)
        self.screen_y = (-self.y_p + 1) * (FIXED_HEIGHT / 2)
        self.screen_coords = (self.screen_x, self.screen_y)

    def update_point(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.coords = np.array([x, y, z, 1])
        self.camera_test_coords = camera1.matrix @ self.coords
        self.x_p = self.camera_test_coords[0] / (self.camera_test_coords[2] * x_projection_coefficient)
        self.y_p = self.camera_test_coords[1] / (self.camera_test_coords[2] * y_projection_coefficient)
        self.screen_x = (self.x_p + 1) * (FIXED_WIDTH / 2)
        self.screen_y = (-self.y_p + 1) * (FIXED_HEIGHT / 2)
        self.screen_coords = (self.screen_x, self.screen_y)

    def draw(self, surface):
        pygame.draw.circle(surface, GRAY_COLOR, self.screen_coords, 5)


class Vertex:
    def __init__(self, x_orientation, y_orientation, z_orientation, center, edge_length):
        self.cube_center = center
        self.edge_length = edge_length
        self.x_orientation = x_orientation
        self.y_orientation = y_orientation
        self.z_orientation = z_orientation
        self.x = self.x_orientation + self.cube_center[0]
        self.y = self.y_orientation + self.cube_center[1]
        self.z = self.z_orientation + self.cube_center[2]
        self.Point = Point(self.x, self.y, self.z)

    def update_vertex(self, center):
        self.cube_center = center
        self.x = self.x_orientation + self.cube_center[0]
        self.y = self.y_orientation + self.cube_center[1]
        self.z = self.z_orientation + self.cube_center[2]
        self.Point.update_point(self.x, self.y, self.z)

    def draw(self, surface):
        self.Point.draw(surface)


class Cube:
    def __init__(self, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0, y_axis_rotation=0,
                 z_axis_rotation=0):
        self.color = color
        self.edge_length = edge_length
        self.x = center[0]
        self.y = center[1]
        self.z = center[2]
        self.Vertex = Vertex
        self.vertices = []
        self.edges = []
        for x in (-self.edge_length, self.edge_length):
            for y in (-self.edge_length, self.edge_length):
                for z in (-self.edge_length, self.edge_length):
                    self.vertices.append(self.Vertex(x, y, z, (self.x, self.y, self.z), self.edge_length))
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



# code to set up pygame window and loop
def main():
    pygame.init()
    clock = pygame.time.Clock()
    base_surface = pygame.Surface((FIXED_WIDTH, FIXED_HEIGHT))
    pygame.mouse.set_visible(False)

    info = pygame.display.Info()
    screen_width = info.current_w
    screen_height = info.current_h

    fullscreen = False
    screen = pygame.display.set_mode((800, 450))

    window = True

    # fov

    # defines points for a cube
    cube1 = Cube(10, (0, -10, 80), GRAY_COLOR, 0, 0, 0)
    cube2 = Cube(10, (20, 10, 80), PINK_COLOR, 0, 0, 0)
    # print(f'fov: {FOV}, fov tan: {x_projection_coefficient} {y_projection_coefficient}, near: {near}')
    origin = Point(0, 0, 0)
    originy = Point(0, 5, 0)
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

        camera1.rotate_camera()
        camera1.matrix_update()
        camera1.move_camera()
        cube1.update_cube()
        cube1.draw_all_edges(base_surface)
        cube1.draw_all_points(base_surface)
        cube2.update_cube()
        cube2.draw_all_edges(base_surface)
        cube2.draw_all_points(base_surface)
        origin.draw(base_surface)
        originy.draw(base_surface)
        origin.update_rotation_point()
        originy.update_rotation_point()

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


if __name__ == '__main__':
    main()
