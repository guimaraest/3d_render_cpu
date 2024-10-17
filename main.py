import math
import numpy as np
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
        self.aspect = screen_width / screen_height
        self.camera = engine.Camera(0, 0, 0, 0, 0, self.aspect)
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
        '''
        updates the projection matrix using the current field of view, aspect ratio, near, and far planes

        :return: None
        '''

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
        # self.yaw += (arduino.values[0] - 523) / 10
        # self.pitch += (arduino.values[1] - 507) / 10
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


class PointWrapper:
    def __init__(self, renderer, x, y, z):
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
        self.obj_center = center
        self.edge_length = edge_length
        self.x_offset = x_offset
        self.y_offset = y_offset
        self.z_offset = z_offset
        self.x = self.x_offset + self.obj_center[0]
        self.y = self.y_offset + self.obj_center[1]
        self.z = self.z_offset + self.obj_center[2]
        self.point = PointWrapper(renderer, self.x, self.y, self.z)

    def update_vertex(self, center):
        self.obj_center = center
        self.x = self.x_offset + self.obj_center[0]
        self.y = self.y_offset + self.obj_center[1]
        self.z = self.z_offset + self.obj_center[2]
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

    def update(self):
        for vertex in self.vertices:
            vertex.update_vertex((self.x, self.y, self.z))

    def draw(self, surf):
        for vertex in self.vertices:
            vertex.draw(surf)
        for edge in self.edges:
            if edge[0].point.is_on_screen and edge[1].point.is_on_screen:
                pygame.draw.line(surf, self.color, edge[0].point.screen_coords, edge[1].point.screen_coords, 8)


class Cube(Obj):
    def __init__(self, renderer, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0,
                 y_axis_rotation=0,
                 z_axis_rotation=0):
        super().__init__(renderer, edge_length, center, color, x_axis_rotation,
                         y_axis_rotation,
                         z_axis_rotation)

        self.vertices.extend(
            Vertex(x, y, z, (self.x, self.y, self.z), self.edge_length, self.renderer)
            for x in (-self.edge_length, self.edge_length)
            for y in (-self.edge_length, self.edge_length)
            for z in (-self.edge_length, self.edge_length)
        )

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


class Plane(Obj):
    def __init__(self, renderer, edge_length=5, center=(0, 0, 100), color=(0, 0, 0), x_axis_rotation=0,
                 y_axis_rotation=0,
                 z_axis_rotation=0):
        super().__init__(renderer, edge_length, center, color, x_axis_rotation,
                         y_axis_rotation,
                         z_axis_rotation)

        self.vertices.extend(
            Vertex(x, y, self.z, (self.x, self.y, self.z), self.edge_length, self.renderer)
            for x in (-self.edge_length, self.edge_length)
            for y in (-self.edge_length, self.edge_length)
        )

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

        self.plane_equation = self.calculate_plane_equation()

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
            if keys[self.keyid] or self.keyid is None:
                return
        if keys[pygame.K_UP]:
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


def main():
    arduino = arduinoserial.SerialConnection('COM6', 9600)
    pygame.init()
    render_processing = Render(FOV, FIXED_WIDTH, FIXED_HEIGHT)

    clock = pygame.time.Clock()
    base_surface = pygame.Surface((FIXED_WIDTH, FIXED_HEIGHT))
    pygame.mouse.set_visible(False)

    info = pygame.display.Info()
    screen_width = info.current_w
    screen_height = info.current_h

    fullscreen = False
    screen = pygame.display.set_mode((800, 450))

    window = True

    collision1_text = Text('collision1 = ', color=BLACK_COLOR, topleft_pos=(10, 10), font_size=30)

    cube1 = Cube(render_processing, 10, (0, 0, 0), GRAY_COLOR)
    cube2 = Cube(render_processing, 10, (100, 0, 0), PINK_COLOR)
    cube3 = Cube(render_processing, 10, (-100, 0, 0), PINK_COLOR)
    cube4 = Cube(render_processing, 10, (0, 100, 0), PINK_COLOR)
    cube5 = Cube(render_processing, 10, (0, -100, 0), PINK_COLOR)
    cube6 = Cube(render_processing, 10, (0, 0, 100), PINK_COLOR)
    cube7 = Cube(render_processing, 10, (0, 0, -100), PINK_COLOR)

    blue_plane = Plane(render_processing, 20, (50, 0, 200), OCEAN_COLOR)
    purple_plane = Plane(render_processing, 20, (-50, 0, 200), PURPLE_COLOR)

    blue_wrapper = ObjMovWrapper(blue_plane, pygame.K_b)
    purple_wrapper = ObjMovWrapper(purple_plane, pygame.K_p)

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
        print(arduino.values)

        cube1.update()
        cube2.update()
        cube3.update()
        cube4.update()
        cube5.update()
        cube6.update()
        cube7.update()

        cube1.draw(base_surface)
        cube2.draw(base_surface)
        cube3.draw(base_surface)
        cube4.draw(base_surface)
        cube5.draw(base_surface)
        cube6.draw(base_surface)
        cube7.draw(base_surface)

        blue_plane.update()
        blue_plane.draw(base_surface)
        blue_wrapper.update()
        purple_plane.update()
        purple_plane.draw(base_surface)
        purple_wrapper.update()

        collision1_text.update_text_str(f'collision1 = {test_collision(blue_plane, purple_plane.vertices[0])}')
        collision1_text.text_blit(base_surface)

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
