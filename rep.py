import math
import pygame
import sys
import engine
import arduinoserial
import render
import numpy as np

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
GRAY_COLOR = (70, 70, 70)
OCEAN_COLOR = (67, 188, 205)
PURPLE_COLOR = (102, 46, 155)
BLACK_COLOR = (20, 18, 4)
FIXED_WIDTH, FIXED_HEIGHT = 1600, 900
FOV = 90


def translate_object_new(obj):
    """
    Creates a new object with translated vertices without modifying the original object.

    :param obj: The original object containing a list of triangles.
    :return: A new object with translated vertices.
    """
    translated_triangles = []

    # Iterate through each triangle in the original object
    for triangle in obj.triangles:
        # Create a new list for the translated vertices
        translated_vertices = []

        # Iterate through each vertex in the triangle
        for vertex in triangle.vertices:
            # Create a new vertex by translating the current vertex's vector
            translated_vector = vertex.vec3d + obj.center
            translated_vertex = engine.Vector(translated_vector[0], translated_vector[1], translated_vector[2])
            translated_vertices.append(translated_vertex)

        # Create a new triangle with the translated vertices
        new_triangle = engine.Triangle(
            (translated_vertices[0].x, translated_vertices[0].y, translated_vertices[0].z),
            (translated_vertices[1].x, translated_vertices[1].y, translated_vertices[1].z),
            (translated_vertices[2].x, translated_vertices[2].y, translated_vertices[2].z)
        )

        # Append the new triangle to the list of translated triangles
        translated_triangles.append(new_triangle)

    # Return a new object (e.g., a new cube) with the translated triangles
    return engine.Obj(obj.center, translated_triangles)


def camera_movement(camera):
    dx, dy = pygame.mouse.get_rel()
    keys = pygame.key.get_pressed()
    camera.yaw += dx / 5
    camera.pitch -= dy / 5
    camera.pitch = max(-89, min(89, camera.pitch))
    pygame.mouse.set_pos((400, 400))
    if keys[pygame.K_LCTRL]:
        velocity = 2
    else:
        velocity = 1
    if keys[pygame.K_d]:
        camera.x += math.sin(math.radians(90 + camera.yaw)) * velocity / 2
        camera.z += math.cos(math.radians(90 + camera.yaw)) * velocity / 2
    if keys[pygame.K_a]:
        camera.x -= math.sin(math.radians(90 + camera.yaw)) * velocity / 2
        camera.z -= math.cos(math.radians(90 + camera.yaw)) * velocity / 2
    if keys[pygame.K_w]:
        camera.x += math.sin(math.radians(camera.yaw)) * velocity
        camera.z += math.cos(math.radians(camera.yaw)) * velocity
    if keys[pygame.K_s]:
        camera.x -= math.sin(math.radians(camera.yaw)) * velocity
        camera.z -= math.cos(math.radians(camera.yaw)) * velocity
    if keys[pygame.K_SPACE]:
        camera.y += 1
    if keys[pygame.K_LSHIFT]:
        camera.y -= 1


def main():
    pygame.init()
    render = rendering.Render(FOV, FIXED_WIDTH, FIXED_HEIGHT)

    clock = pygame.time.Clock()
    base_surface = pygame.Surface((FIXED_WIDTH, FIXED_HEIGHT))
    pygame.mouse.set_visible(False)

    info = pygame.display.Info()
    screen_width = info.current_w
    screen_height = info.current_h

    fullscreen = False
    screen = pygame.display.set_mode((800, 450))

    window = True

    light_dir = np.array([0, 0, -1])
    light_dir = light_dir / np.linalg.norm(light_dir)

    light = engine.Vector(0, 0, -1)
    cube_builder = engine.ConcreteTriangularBuilder()

    cube1 = engine.construct_cube(cube_builder, (0, 0, 200))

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
        camera_movement(render.camera)
        render.update()
        base_surface.fill(WHITE_COLOR)
        light = engine.Vector(*(light.vec4d @ render.view_matrix))
        for triangle in translate_object_new(cube1).triangles:
            render.render_triangle(triangle, base_surface)

        if fullscreen:
            scaled_surface = pygame.transform.scale(base_surface, (screen_width, screen_height))
            screen.blit(scaled_surface, (0, 0))
        else:
            scaled_surface = pygame.transform.scale(base_surface, (800, 450))
            screen.blit(scaled_surface, (0, 0))

        pygame.display.flip()
        clock.tick(300)

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()

'''
WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
GRAY_COLOR = (70, 70, 70)
FIXED_WIDTH, FIXED_HEIGHT = 1600, 900
FOV = 90


class Text:
    def __init__(self, string='error', font_size=14, color=(220, 222, 163), center_arg=(400, 270), change_center=True):
        self.font_size = font_size
        self.color = color
        self.string = string
        try:
            self.font = pygame.font.Font('Apple ][.ttf', self.font_size)
        except (FileNotFoundError, pygame.error):
            self.font = pygame.font.SysFont(None, self.font_size)
        self.surf = self.font.render(self.string, True, self.color)
        if change_center:
            self.rect = self.surf.get_rect(center=(center_arg))
        elif not change_center:
            self.rect = self.surf.get_rect()

    def update_text_str(self, string):
        self.surf = self.font.render(string, True, self.color)

    def text_blit(self, base_surface):
        base_surface.blit(self.surf, self.rect.topleft)


class Render:
    def __init__(self, fov, screen_width, screen_height):
        self.camera = Camera(fov, 0, 0, 0, 0, 0, screen_width, screen_height)
        self.fov = fov
        self.aspect = screen_width / screen_height
        self.x_proj, self.y_proj = self.projection_coefficient()

    def projection_coefficient(self):
        x_projection_coefficient = math.tan(math.radians(self.fov / 2))
        y_projection_coefficient = math.atan(math.tan(math.radians(self.fov) / 2) / self.aspect)
        return x_projection_coefficient, y_projection_coefficient

    def view_space_project(self, point):
        return self.camera.view_matrix @ point.homogenous_vector

    def cull(self, vspace_vector):
        if vspace_vector[2] < 0:
            return True
        return False

    def project(self, view_space_vector):
        screen_x = (view_space_vector[0] / (view_space_vector[2] * self.x_proj) + 1) * (FIXED_WIDTH / 2)
        screen_y = (view_space_vector[1] / (view_space_vector[2] * self.y_proj) + 1) * (FIXED_HEIGHT / 2)
        return screen_x, screen_y

    def draw(self, point, surface):
        if point.is_on_screen:
            pygame.draw.circle(surface, GRAY_COLOR, point.screen_coords, 5)

    def update(self):
        self.camera.update_rotation()
        self.camera.update_matrix()
        self.camera.update_movement()


class Camera(engine.Camera):
    def __init__(self, fov, x, y, z, yaw, pitch, screen_width, screen_height):
        super().__init__(fov, x, y, z, yaw, pitch, screen_width, screen_height)
        self.update()
        self.velocity = 1

    def update_rotation(self):
        dx, dy = pygame.mouse.get_rel()
        self.yaw += dx / 4
        self.pitch -= dy / 4
        pygame.mouse.set_pos((self.screen_width // 2, self.screen_height // 2))

    def update_movement(self, serial_control=None):
        keys = pygame.key.get_pressed()
        if serial_control is None:
            if keys[pygame.K_LCTRL]:
                self.velocity = 2
            else:
                self.velocity = 1
            if keys[pygame.K_d]:
                self.x -= math.sin(math.radians(90 + self.yaw % 360))
                self.z -= math.cos(math.radians(90 + self.yaw % 360))
            if keys[pygame.K_a]:
                self.x += math.sin(math.radians(90 + self.yaw % 360))
                self.z += math.cos(math.radians(90 + self.yaw % 360))
            if keys[pygame.K_w]:
                self.x -= math.sin(math.radians(self.yaw % 360)) * self.velocity
                self.z -= math.cos(math.radians(self.yaw % 360)) * self.velocity
            if keys[pygame.K_s]:
                self.x += math.sin(math.radians(self.yaw % 360)) * self.velocity
                self.z += math.cos(math.radians(self.yaw % 360)) * self.velocity
            if keys[pygame.K_SPACE]:
                self.y += 1
            if keys[pygame.K_LSHIFT]:
                self.y -= 1
        else:
            if serial_control.values[1] > 600:
                self.x -= math.sin(math.radians(90 + self.yaw % 360))
                self.z -= math.cos(math.radians(90 + self.yaw % 360))
            if serial_control.values[1] < 400:
                self.x += math.sin(math.radians(90 + self.yaw % 360))
                self.z += math.cos(math.radians(90 + self.yaw % 360))
            if serial_control.values[0] > 600:
                self.x -= math.sin(math.radians(self.yaw % 360))
                self.z -= math.cos(math.radians(self.yaw % 360))
            if serial_control.values[0] < 400:
                self.x += math.sin(math.radians(self.yaw % 360))
                self.z += math.cos(math.radians(self.yaw % 360))
            if keys[pygame.K_SPACE]:
                self.y -= 1
            if keys[pygame.K_LSHIFT]:
                self.y += 1


class Point:
    def __init__(self, x, y, z, renderer):
        self.renderer = renderer
        self.point = engine.Point(x, y, z)
        self.view_space_vector = self.renderer.view_space_project(self.point)
        if self.renderer.cull(self.view_space_vector):
            self.is_on_screen = True
            self.screen_coords = self.renderer.project(self.view_space_vector)
        else:
            self.is_on_screen = False

    def update(self, x, y, z):
        self.point = engine.Point(x, y, z)
        self.view_space_vector = self.renderer.view_space_project(self.point)
        if self.renderer.cull(self.view_space_vector):
            self.is_on_screen = True
            self.screen_coords = self.renderer.project(self.view_space_vector)
        else:
            self.is_on_screen = False


class Vertex:
    def __init__(self, x_orientation, y_orientation, z_orientation, center, edge_length, renderer):
        self.renderer = renderer
        self.cube_center = center
        self.edge_length = edge_length
        self.x_orientation = x_orientation
        self.y_orientation = y_orientation
        self.z_orientation = z_orientation
        self.x = self.x_orientation + self.cube_center[0]
        self.y = self.y_orientation + self.cube_center[1]
        self.z = self.z_orientation + self.cube_center[2]
        self.point = Point(self.x, self.y, self.z, renderer)

    def update_vertex(self, center):
        self.cube_center = center
        self.x = self.x_orientation + self.cube_center[0]
        self.y = self.y_orientation + self.cube_center[1]
        self.z = self.z_orientation + self.cube_center[2]
        self.point.update(self.x, self.y, self.z)

    def draw(self, surface):
        self.renderer.draw(self.point, surface)


class Cube:
    def __init__(self, renderer, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0,
                 y_axis_rotation=0,
                 z_axis_rotation=0):
        self.renderer = renderer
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
                    self.vertices.append(
                        self.Vertex(x, y, z, (self.x, self.y, self.z), self.edge_length, self.renderer))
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


    def update_cube(self, surf):
        self.update_all()
        self.draw_all_edges(surf)
        self.draw_all_points(surf)

    def update_all(self):
        for vertex in self.vertices:
            vertex.update_vertex((self.x, self.y, self.z))

    def draw_all_points(self, surface):
        for vertex in self.vertices:
            vertex.draw(surface)

    def draw_all_edges(self, surface):
        for edge in self.edges:
            if edge[0].point.is_on_screen and edge[1].point.is_on_screen:
                pygame.draw.line(surface, self.color, edge[0].point.screen_coords, edge[1].point.screen_coords, 8)



def main():
    render_processing = Render(FOV, FIXED_WIDTH, FIXED_HEIGHT)
    arduino = arduinoserial.SerialConnection('COM4', 9600)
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

    cube1 = Cube(render_processing, 10, (0, 0, 0), GRAY_COLOR, 0, 0, 0)
    cube2 = Cube(render_processing, 10, (100, 0, 0), PINK_COLOR, 0, 0, 0)
    cube3 = Cube(render_processing, 10, (-100, 0, 0), PINK_COLOR, 0, 0, 0)
    cube4 = Cube(render_processing, 10, (0, 100, 0), PINK_COLOR, 0, 0, 0)
    cube5 = Cube(render_processing, 10, (0, -100, 0), PINK_COLOR, 0, 0, 0)
    cube6 = Cube(render_processing, 10, (0, 0, 100), PINK_COLOR, 0, 0, 0)
    cube7 = Cube(render_processing, 10, (0, 0, -100), PINK_COLOR, 0, 0, 0)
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
        render_processing.update()
        cube1.update_cube(base_surface)
        cube2.update_cube(base_surface)
        cube3.update_cube(base_surface)
        cube4.update_cube(base_surface)
        cube5.update_cube(base_surface)
        cube6.update_cube(base_surface)
        cube7.update_cube(base_surface)

        if fullscreen:
            scaled_surface = pygame.transform.scale(base_surface, (screen_width, screen_height))
            screen.blit(scaled_surface, (0, 0))
        else:
            scaled_surface = pygame.transform.scale(base_surface, (800, 450))
            screen.blit(scaled_surface, (0, 0))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    arduino.stop()
    sys.exit()


if __name__ == '__main__':
    main()
'''
'''
#backup
class SerialConnection:
    def __init__(self, port, baud_rate=9600):
        self.port = port
        self.baud_rate = baud_rate
        try:
            self.ser = serial.Serial(port, baud_rate)
            time.sleep(2)
        except serial.SerialException as e:
            print(f'Error: {e}')
        self.running = True
        self.values = [0, 0, 0]
        self.thread = threading.Thread(target=self.read_data)
        self.thread.start()

    def read_data(self):
        while self.running:
            if self.ser.in_waiting:
                try:
                    data = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    str_values = data.split('/')
                    self.values = list(map(int, str_values))
                except Exception as e:
                    print(f'Error reading data: {e}')

    def stop(self):
        self.running = False
        self.thread.join()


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

    def draw(point, surface):
        pygame.draw.circle(surface, GRAY_COLOR, project(point), 


        def projection_coefficient(fov, screen_width, screen_height):
    x_projection_coefficient = math.tan(math.radians(fov / 2))
    y_projection_coefficient = math.atan(math.tan(math.radians(fov) / 2) / (screen_width / screen_height))

    return x_projection_coefficient, y_projection_coefficient


x_projection_coefficient, y_projection_coefficient, near = projection_coefficient(FOV, FIXED_WIDTH, FIXED_HEIGHT)



&obj reformating

import math
import pygame
import sys
import engine
import arduinoserial

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
GRAY_COLOR = (70, 70, 70)
OCEAN_COLOR = (67, 188, 205)
PURPLE_COLOR = (102, 46, 155)
BLACK_COLOR = (20, 18, 4)
FIXED_WIDTH, FIXED_HEIGHT = 1600, 900
FOV = 90


class Text:
    def __init__(self, string='error', font_size=14, color=(220, 222, 163), topleft_pos=(100, 100), change_center=True):
        self.font_size = font_size
        self.color = color
        self.string = string
        try:
            self.font = pygame.font.Font('Outfit-Light.ttf', self.font_size)
        except (FileNotFoundError, pygame.error):
            self.font = pygame.font.SysFont(None, self.font_size)
        self.surf = self.font.render(self.string, True, self.color)
        if change_center:
            self.rect = self.surf.get_rect(topleft=(topleft_pos))
        elif not change_center:
            self.rect = self.surf.get_rect()

    def update_text_str(self, string):
        self.surf = self.font.render(string, True, self.color)

    def text_blit(self, base_surface):
        base_surface.blit(self.surf, self.rect.topleft)


class Render:
    def __init__(self, fov, screen_width, screen_height):
        self.camera = Camera(fov, 0, 0, 0, 0, 0, screen_width, screen_height)
        self.fov = fov
        self.aspect = screen_width / screen_height
        self.x_proj, self.y_proj = self.projection_coefficient()

    def projection_coefficient(self):
        x_projection_coefficient = math.tan(math.radians(self.fov / 2))
        y_projection_coefficient = math.atan(math.tan(math.radians(self.fov) / 2) / self.aspect)
        return x_projection_coefficient, y_projection_coefficient

    def view_space_project(self, point):
        return self.camera.view_matrix @ point.homogenous_vector

    def cull(self, vspace_vector):
        if vspace_vector[2] < 0:
            return True
        return False

    def project(self, view_space_vector):
        screen_x = (view_space_vector[0] / (view_space_vector[2] * self.x_proj) + 1) * (FIXED_WIDTH / 2)
        screen_y = (view_space_vector[1] / (view_space_vector[2] * self.y_proj) + 1) * (FIXED_HEIGHT / 2)
        return screen_x, screen_y

    def draw(self, point, surface):
        if point.is_on_screen:
            pygame.draw.circle(surface, GRAY_COLOR, point.screen_coords, 5)

    def update(self):
        self.camera.update_rotation()
        self.camera.update_matrix()
        self.camera.update_movement()


class Camera(engine.CameraEngine):
    def __init__(self, fov, x, y, z, yaw, pitch, screen_width, screen_height):
        super().__init__(fov, x, y, z, yaw, pitch, screen_width, screen_height)
        self.update()
        self.velocity = 1

    def update_rotation(self):
        dx, dy = pygame.mouse.get_rel()
        self.yaw += dx / 4
        self.pitch -= dy / 4
        pygame.mouse.set_pos((self.screen_width // 2, self.screen_height // 2))

    def update_movement(self, serial_control=None):
        keys = pygame.key.get_pressed()
        if serial_control is None:
            if keys[pygame.K_LCTRL]:
                self.velocity = 2
            else:
                self.velocity = 1
            if keys[pygame.K_d]:
                self.x -= math.sin(math.radians(90 + self.yaw % 360)) * self.velocity / 2
                self.z -= math.cos(math.radians(90 + self.yaw % 360)) * self.velocity / 2
            if keys[pygame.K_a]:
                self.x += math.sin(math.radians(90 + self.yaw % 360)) * self.velocity / 2
                self.z += math.cos(math.radians(90 + self.yaw % 360)) * self.velocity / 2
            if keys[pygame.K_w]:
                self.x -= math.sin(math.radians(self.yaw % 360)) * self.velocity
                self.z -= math.cos(math.radians(self.yaw % 360)) * self.velocity
            if keys[pygame.K_s]:
                self.x += math.sin(math.radians(self.yaw % 360)) * self.velocity
                self.z += math.cos(math.radians(self.yaw % 360)) * self.velocity
            if keys[pygame.K_SPACE]:
                self.y += 1
            if keys[pygame.K_LSHIFT]:
                self.y -= 1
        else:
            if serial_control.values[1] > 600:
                self.x -= math.sin(math.radians(90 + self.yaw % 360))
                self.z -= math.cos(math.radians(90 + self.yaw % 360))
            if serial_control.values[1] < 400:
                self.x += math.sin(math.radians(90 + self.yaw % 360))
                self.z += math.cos(math.radians(90 + self.yaw % 360))
            if serial_control.values[0] > 600:
                self.x -= math.sin(math.radians(self.yaw % 360))
                self.z -= math.cos(math.radians(self.yaw % 360))
            if serial_control.values[0] < 400:
                self.x += math.sin(math.radians(self.yaw % 360))
                self.z += math.cos(math.radians(self.yaw % 360))
            if keys[pygame.K_SPACE]:
                self.y -= 1
            if keys[pygame.K_LSHIFT]:
                self.y += 1


class Point:
    def __init__(self, x, y, z, renderer):
        self.renderer = renderer
        self.point = engine.Point(x, y, z)
        self.view_space_vector = self.renderer.view_space_project(self.point)
        if self.renderer.cull(self.view_space_vector):
            self.is_on_screen = True
            self.screen_coords = self.renderer.project(self.view_space_vector)
        else:
            self.is_on_screen = False

    def update(self, x, y, z):
        self.point = engine.Point(x, y, z)
        self.view_space_vector = self.renderer.view_space_project(self.point)
        if self.renderer.cull(self.view_space_vector):
            self.is_on_screen = True
            self.screen_coords = self.renderer.project(self.view_space_vector)
        else:
            self.is_on_screen = False


class Vertex:
    def __init__(self, x_offset, y_offset, z_offset, center, edge_length, renderer):
        self.renderer = renderer
        self.cube_center = center
        self.edge_length = edge_length
        self.x_offset = x_offset
        self.y_offset = y_offset
        self.z_offset = z_offset
        self.x = self.x_offset + self.cube_center[0]
        self.y = self.y_offset + self.cube_center[1]
        self.z = self.z_offset + self.cube_center[2]
        self.point = Point(self.x, self.y, self.z, renderer)

    def update_vertex(self, center):
        self.cube_center = center
        self.x = self.x_offset + self.cube_center[0]
        self.y = self.y_offset + self.cube_center[1]
        self.z = self.z_offset + self.cube_center[2]
        self.point.update(self.x, self.y, self.z)

    def draw(self, surface):
        self.renderer.draw(self.point, surface)

class Obj:
    def __init__(self, renderer, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0,
                 y_axis_rotation=0,
                 z_axis_rotation=0):
        self.renderer = renderer
        self.color = color
        self.edge_length = edge_length
        self.x = center[0]
        self.y = center[1]
        self.z = center[2]
        self.vertices = []
        self.edges = []

class Cube:
    def __init__(self, renderer, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0,
                 y_axis_rotation=0,
                 z_axis_rotation=0):
        self.renderer = renderer
        self.color = color
        self.edge_length = edge_length
        self.x = center[0]
        self.y = center[1]
        self.z = center[2]
        self.vertices = []
        self.edges = []
        for x in (-self.edge_length, self.edge_length):
            for y in (-self.edge_length, self.edge_length):
                for z in (-self.edge_length, self.edge_length):
                    self.vertices.append(
                        Vertex(x, y, z, (self.x, self.y, self.z), self.edge_length, self.renderer))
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

    def update(self, surf):
        self.update_all()
        self.draw_all_edges(surf)
        self.draw_all_points(surf)

    def update_all(self):
        for vertex in self.vertices:
            vertex.update_vertex((self.x, self.y, self.z))

    def draw_all_points(self, surface):
        for vertex in self.vertices:
            vertex.draw(surface)

    def draw_all_edges(self, surface):
        for edge in self.edges:
            if edge[0].point.is_on_screen and edge[1].point.is_on_screen:
                pygame.draw.line(surface, self.color, edge[0].point.screen_coords, edge[1].point.screen_coords, 8)


class Plane:
    def __init__(self, renderer, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0,
                 y_axis_rotation=0,
                 z_axis_rotation=0):
        self.renderer = renderer
        self.color = color
        self.edge_length = edge_length
        self.x = center[0]
        self.y = center[1]
        self.z = center[2]
        self.vertices = []
        self.edges = []
        for x in (-self.edge_length, self.edge_length):
            for y in (-self.edge_length, self.edge_length):
                for z in (-self.edge_length, self.edge_length):
                    self.vertices.append(
                        Vertex(x, y, z, (self.x, self.y, self.z), self.edge_length, self.renderer))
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

    def update(self, surf):
        self.update_all()
        self.draw_all_edges(surf)
        self.draw_all_points(surf)

    def update_all(self):
        for vertex in self.vertices:
            vertex.update_vertex((self.x, self.y, self.z))

    def draw_all_points(self, surface):
        for vertex in self.vertices:
            vertex.draw(surface)

    def draw_all_edges(self, surface):
        for edge in self.edges:
            if edge[0].point.is_on_screen and edge[1].point.is_on_screen:
                pygame.draw.line(surface, self.color, edge[0].point.screen_coords, edge[1].point.screen_coords, 8)


class MovObjWrapper:
    def __init__(self, obj, keyid):
        self.keyid = keyid
        self.obj = obj

    def update(self, surf):
        self.obj.update(surf)
        keys = pygame.key.get_pressed()
        velocity = 2
        if keys[pygame.K_LEFT] and keys[self.keyid]:
            self.obj.x -= velocity
        if keys[pygame.K_RIGHT] and keys[self.keyid]:
            self.obj.x += velocity
        if keys[pygame.K_DOWN] and keys[self.keyid]:
            self.obj.z -= velocity
        if keys[pygame.K_UP] and keys[self.keyid]:
            self.obj.z += velocity


def main():
    render_processing = Render(FOV, FIXED_WIDTH, FIXED_HEIGHT)
    arduino = arduinoserial.SerialConnection('COM4', 9600)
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

    collision_text = Text('collision = False', color=BLACK_COLOR, topleft_pos=(10, 10), font_size=30)
    cube1 = Cube(render_processing, 10, (0, 0, 0), GRAY_COLOR, 0, 0, 0)
    cube2 = Cube(render_processing, 10, (100, 0, 0), PINK_COLOR, 0, 0, 0)
    cube3 = Cube(render_processing, 10, (-100, 0, 0), PINK_COLOR, 0, 0, 0)
    cube4 = Cube(render_processing, 10, (0, 100, 0), PINK_COLOR, 0, 0, 0)
    cube5 = Cube(render_processing, 10, (0, -100, 0), PINK_COLOR, 0, 0, 0)
    cube6 = Cube(render_processing, 10, (0, 0, 100), PINK_COLOR, 0, 0, 0)
    cube7 = Cube(render_processing, 10, (0, 0, -100), PINK_COLOR, 0, 0, 0)
    blue_cube = Cube(render_processing, 20, (50, 0, 200), OCEAN_COLOR, 0, 0, 0)
    purple_cube = Cube(render_processing, 20, (-50, 0, 200), PURPLE_COLOR, 0, 0, 0)
    blue_wrapper = MovObjWrapper(blue_cube, pygame.K_b)
    purple_wrappper = MovObjWrapper(purple_cube, pygame.K_p)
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
        render_processing.update()
        cube1.update(base_surface)
        cube2.update(base_surface)
        cube3.update(base_surface)
        cube4.update(base_surface)
        cube5.update(base_surface)
        cube6.update(base_surface)
        cube7.update(base_surface)
        blue_wrapper.update(base_surface)
        purple_wrappper.update(base_surface)
        origin.draw(base_surface)
        originy.draw(base_surface)
        origin.update_rotation_point()
        originy.update_rotation_point()
        collision_text.update_text_str(f'collision = ')
        collision_text.text_blit(base_surface)

        if fullscreen:
            scaled_surface = pygame.transform.scale(base_surface, (screen_width, screen_height))
            screen.blit(scaled_surface, (0, 0))
        else:
            scaled_surface = pygame.transform.scale(base_surface, (800, 450))
            screen.blit(scaled_surface, (0, 0))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    arduino.stop()
    sys.exit()


if __name__ == '__main__':
    main()










    point shit
class PointMovWrapper:
    def __init__(self, point, keyid):
        self.keyid = keyid
        self.point = point

    def update(self):
        keys = pygame.key.get_pressed()
        velocity = 2
        if keys[pygame.K_LEFT] and keys[self.keyid]:
            self.point.point.update(self.point.point.x - velocity, self.point.point.y, self.point.point.z)
        if keys[pygame.K_RIGHT] and keys[self.keyid]:
            self.point.point.update(self.point.point.x + velocity, self.point.point.y, self.point.point.z)
        if keys[pygame.K_DOWN] and keys[self.keyid]:
            self.point.point.update(self.point.point.x, self.point.point.y, self.point.point.z - velocity)
        if keys[pygame.K_UP] and keys[self.keyid]:
            self.point.point.update(self.point.point.x, self.point.point.y, self.point.point.z + velocity)








            scrapped cull vertices camera method
                def cull_vertices(self, vertices):
        inside_vertices = []

        for vertex in vertices:
            is_inside = True

            for normal, d in self.frustum_planes.values():
                # Calculate the distance from the vertex to the plane
                distance = np.dot(normal, vertex.Point.point.vector) + d
                if distance < 0:  # If distance is negative, the vertex is outside the frustum
                    is_inside = False
                    break

            if is_inside:
                inside_vertices.append(vertex)

        return inside_vertices












used to be on engine file, moved to rendering
class Camera:
    # calculate view space, culling and rendering
    def __init__(self, x=0, y=0, z=0, yaw=0, pitch=0, aspect=16 / 9):
        self.x = x
        self.y = y
        self.z = z
        self.yaw = yaw
        self.pitch = pitch
        self.aspect = aspect
        self.update_view_matrix()

    def update_view_matrix(self):
        """
        calculates rotation and translation matrices for homogeneous coordinates

        :return: None
        """

        ryaw = math.radians(self.yaw % 360)
        rpitch = math.radians(self.pitch % 360)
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

        self.view_matrix = np.linalg.inv(self.rotation_matrix) @ self.translation_matrix


class Render:
    def __init__(self, fov, screen_width, screen_height):
        self.aspect = screen_width / screen_height
        self.camera = Camera(0, 0, 0, 0, 0, self.aspect)
        self.fov = fov
        self.x_proj, self.y_proj = self.projection_coefficient()
        self.far = 10
        self.near = 1
        self.update_projection_matrix()

    def projection_coefficient(self):
        x_projection_coefficient = math.tan(math.radians(self.fov / 2))
        y_projection_coefficient = math.atan(math.tan(math.radians(self.fov) / 2) / self.aspect)
        return x_projection_coefficient, y_projection_coefficient

    def view_space_project(self, point):
        return self.camera.view_matrix @ point.homogenous_vector

    def update_projection_matrix(self):

        updates the projection matrix using the current field of view, aspect ratio, near, and far planes

        :return: None


        f = 1 / np.tan(np.radians(self.fov) / 2)

        self.proj_matrix = np.array([
            [f / self.aspect, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (self.far + self.near) / (self.near - self.far),
             (2 * self.far * self.near) / (self.near - self.far)],
            [0, 0, -1, 0]
        ])

    def cull(self, vspace_vector):
        if vspace_vector[2] < 0:
            return True
        return False

    def project(self, view_space_vector, screen):
        screen_x = (view_space_vector[0] / (view_space_vector[2] * self.x_proj) + 1) * (screen.width)
        screen_y = (view_space_vector[1] / (view_space_vector[2] * self.y_proj) + 1) * (screen.height)
        return screen_x, screen_y

    def draw(self, point, surface):
        if point.is_on_screen:
            pygame.draw.circle(surface, (0, 0, 0), point.screen_coords, 5)





    def calculate_plane_equation(self):
        """ --GPT CODE-- """
        # Choose three vertices
        p1, p2, p3 = self.vertices[0], self.vertices[1], self.vertices[2]

        # Calculate the normal vector using the cross product
        u = (p2.x - p1.x, p2.y - p1.y, p2.z - p1.z)  # Vector p1 to p2
        v = (p3.x - p1.x, p3.y - p1.y, p3.z - p1.z)  # Vector p1 to p3

        # Cross product u x v
        A = u[1] * v[2] - u[2] * v[1]
        B = u[2] * v[0] - u[0] * v[2]
        C = u[0] * v[1] - u[1] * v[0]

        # Calculate D using point p1
        D = -(A * p1.x + B * p1.y + C * p1.z)

        return (A, B, C, D)  # Returns coefficients of the plane equation

    def update(self):
        super().update()
        self.plane_equation = self.calculate_plane_equation()


class ObjMovWrapper:
    def __init__(self, obj, keyid):
        self.keyid = keyid
        self.obj = obj

    def update(self):
        keys = pygame.key.get_pressed()
        velocity = 2
        if self.keyid is not None:
            if not keys[self.keyid]:
                return
        if keys[pygame.K_LEFT]:
            self.obj.x -= velocity
        if keys[pygame.K_RIGHT]:
            self.obj.x += velocity
        if keys[pygame.K_DOWN]:
            self.obj.z -= velocity
        if keys[pygame.K_UP]:
            self.obj.z += velocity


def test_collision(plane, point):
    equation = point.x * plane.plane_equation[0] + point.y * plane.plane_equation[1] + point.z * plane.plane_equation[
        2] + plane.plane_equation[3]
    return equation

'''

