import copy
import math
import numpy as np
import pygame
import sys
import engine
import render
import time
import random

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
LIGHT_GRAY_COLOR = (205, 209, 190)
GRAY_COLOR = (70, 70, 70)
OCEAN_COLOR = (67, 188, 205)
PURPLE_COLOR = (102, 46, 155)
BLACK_COLOR = (4, 4, 4)
FIXED_WIDTH, FIXED_HEIGHT = 1600, 900
FOV = 70

builder = engine.ObjectScaffold()
# arduino = arduinoserial.SerialConnection('COM6')
# arduino.connect()
arduino_controls = False


class Timer:
    def __init__(self, interval):
        self.last_update = 0
        self.interval = interval

    def tick(self):
        if pygame.time.get_ticks() - self.last_update > self.interval:
            self.last_update = pygame.time.get_ticks()
            return True
        return False


class Ship:
    def __init__(self, center, half_extents):
        self.half_extents = np.array(half_extents)
        engine.construct_from_obj_file(builder, 'alienship3.obj', center)
        builder.define_hitbox(self.half_extents)
        self.model = builder.get_object()
        self.center = np.array(center)
        self.roll = 0

    def update(self):
        rroll = math.radians(self.roll)
        self.model.object_matrix = np.array(
            [[math.cos(rroll), -math.sin(rroll), 0, self.center[0]],
             [math.sin(rroll), math.cos(rroll), 0, self.center[1]],
             [0, 0, 1, self.center[2]],
             [0, 0, 0, 1]])

        l = 190
        vel = 3
        keys = pygame.key.get_pressed()
        if not arduino_controls:
            if keys[pygame.K_w] and self.center[1] < l / 2:
                self.center[1] += vel
            if keys[pygame.K_s] and self.center[1] > -l / 2:
                self.center[1] -= vel
            if keys[pygame.K_a] and self.center[0] > -l:
                self.center[0] -= vel * 2
            if keys[pygame.K_d] and self.center[0] < l:
                self.center[0] += vel * 2
        else:
            if arduino.values is not None:
                if arduino.values[0] > 650 and self.center[1] < l:
                    self.center[1] += vel
                if arduino.values[0] < 350 and self.center[1] > -l:
                    self.center[1] -= vel
                if arduino.values[1] > 650 and self.center[0] < l:
                    self.center[0] += vel * 2
                if arduino.values[1] < 350 and self.center[0] > -l:
                    self.center[0] -= vel * 2
        self.roll = self.center[0] / 5
        self.model.hitbox = np.array(
            [[-self.half_extents + self.center], [self.half_extents + self.center]])
        print(self.model.hitbox)


class Particle:
    def __init__(self, center=(0, 0, 0), length=-7, color=(243, 247, 240), aceleration=0.8, velocity=1):
        self.center = np.array(center)
        self.object_matrix = np.array([
            [1, 0, 0, self.center[0]],
            [0, 1, 0, self.center[1]],
            [0, 0, 1, self.center[2]],
            [0, 0, 0, 1]
        ])
        self.triangle = engine.Triangle((0, 0, 0), (0, 0, length), (0, 0, length))
        self.triangle.color = color
        self.triangles = [self.triangle]
        self.aceleration = aceleration
        self.velocity = velocity

    def update(self, view_matrix):
        self.center[2] += self.velocity
        self.velocity += self.aceleration
        translation_matrix = np.array([
            [1, 0, 0, self.center[0]],
            [0, 1, 0, self.center[1]],
            [0, 0, 1, self.center[2]],
            [0, 0, 0, 1]
        ])
        self.object_matrix = np.linalg.inv(view_matrix) @ translation_matrix


class Bullet:
    def __init__(self, center=(0, 0, 0), length=-7, color=(243, 247, 240), aceleration=0.8, velocity=1):
        self.center = np.array(center)
        self.object_matrix = np.array([
            [1, 0, 0, self.center[0]],
            [0, 1, 0, self.center[1]],
            [0, 0, 1, self.center[2]],
            [0, 0, 0, 1]
        ])
        self.triangle = engine.Triangle((0, 0, 0), (-1.5, 0, length), (1.5, 0, length))
        self.triangle.color = color
        self.triangles = [self.triangle]
        self.aceleration = aceleration
        self.velocity = velocity
        self.hitbox = np.array([[self.center[0] - 2, self.center[1] - 2, self.center[2]],
                                [self.center[0] + 2, self.center[1] + 2, self.center[2] + length]])

    def update(self):
        self.center[2] += self.velocity
        self.velocity += self.aceleration
        translation_matrix = np.array([
            [1, 0, 0, self.center[0]],
            [0, 1, 0, self.center[1]],
            [0, 0, 1, self.center[2]],
            [0, 0, 0, 1]
        ])
        self.object_matrix = translation_matrix


def chat_commands(chat_input, scope):
    if chat_input.startswith('/'):
        parts = chat_input[1:].split(' ', 1)
        command_name = parts[0]

        if command_name == 'execute' and len(parts) > 1:
            code_to_run = parts[1]
            try:
                exec(code_to_run, scope)
            except Exception as exec_error:
                print(f'Error: {exec_error}')
            return ''
        else:
            return f'Unknown command: {command_name}'
    else:
        print(chat_input)
        return ''


def collide(object1, object2):
    box1 = object1.hitbox
    box2 = object2.hitbox
    return np.all(box1[1] > box2[0]) and np.all(box2[1] > box1[0])


# def ship_movement(ship):
#     keys = pygame.key.get_pressed()
#     if keys[pygame.K_w]:
#         ship.center[1] += 3
#     if keys[pygame.K_s]:
#         ship.center[1] -= 3
#     if keys[pygame.K_a]:
#         ship.center[0] -= 3
#     if keys[pygame.K_d]:
#         ship.center[0] += 3


def camera_rotation(camera, sensitivity=1):
    dx, dy = pygame.mouse.get_rel()

    camera.yaw += dx * sensitivity / 5
    camera.yaw %= 360
    if camera.yaw > 180:
        camera.yaw -= 360
    elif camera.yaw < -180:
        camera.yaw += 360

    camera.pitch -= dy * sensitivity / 5
    camera.pitch = max(-89, min(89, camera.pitch))

    pygame.mouse.set_pos((400, 400))


def camera_arduino_movement(camera, arduino):
    keys = pygame.key.get_pressed()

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
    if arduino.values[0] > 600:
        camera.y += 4


def camera_movement(camera):
    keys = pygame.key.get_pressed()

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


pygame.init()

clock = pygame.time.Clock()
base_surface = pygame.Surface((FIXED_WIDTH, FIXED_HEIGHT))
pygame.mouse.set_visible(False)

rendering_manager = render.Render(FOV, base_surface, FIXED_WIDTH, FIXED_HEIGHT)

info = pygame.display.Info()
screen_width = info.current_w
screen_height = info.current_h

fullscreen = False
screen = pygame.display.set_mode((800, 450))

window = True

background_surf = pygame.image.load('assets/Background3.png').convert()

# chat commands
chat_input = ''
is_chat_active = False

# debug info
pos_text = Text('x | y | z', color=PURPLE_COLOR, topleft_pos=(10, 10), font_size=25)
angles_text = Text('yaw | pitch', color=PURPLE_COLOR, topleft_pos=(10, 35), font_size=25)
mspt_text = Text('mspt', color=PURPLE_COLOR, topleft_pos=(10, 60), font_size=25)

chat_text = Text('', color=GRAY_COLOR, topleft_pos=(0, 840), font_size=25)
chat_box = pygame.Surface((750, chat_text.surf.get_height()))
chat_box.fill((13, 13, 13))
score_text = Text('', color=(248, 102, 36), topleft_pos=(20, 20), font_size=50)
od = 80
z = 500
obstacle_orientations = [(x, y, z) for x in (od, 0, -od)
                         for y in (od, 0, -od)]
scene = []
particles = []
obstacles = []
bullets = []
timer2000ms = Timer(1000)
timer300ms = Timer(300)
score = 0
multiplier = 1

rendering_manager.camera.pitch = -10

ship = Ship((0, 0, 0), (20, 20, 20))

obstacle_template = engine.construct_cube(builder, 25, (0, 0, 0), WHITE_COLOR)

game_loop = True
collision = False

while window:
    start_time = time.perf_counter()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            window = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if is_chat_active:
                    is_chat_active = not is_chat_active
                    pygame.mouse.set_visible(False)
                    pygame.mouse.set_pos((400, 400))
                    pygame.mouse.get_rel()
                    chat_input = ''
                else:
                    window = False
            if event.key == pygame.K_F11:
                fullscreen = not fullscreen
                if fullscreen:
                    screen = pygame.display.set_mode((screen_width, screen_height), pygame.FULLSCREEN)
                else:
                    screen = pygame.display.set_mode((800, 450))
            if event.key == pygame.K_RETURN and is_chat_active:
                chat_input = chat_commands(chat_input, locals())
            elif is_chat_active:
                if event.key == pygame.K_BACKSPACE:
                    chat_input = chat_input[:-1]
                else:
                    chat_input += event.unicode
            if event.key == pygame.K_y:
                if not is_chat_active:
                    is_chat_active = True
                    pygame.mouse.set_visible(True)
    # if arduino.values is not None:
    #     if not arduino.values[3]:
    #         game_loop = False
    #     if not arduino.values[4]:
    # if pygame.key.get_pressed()[pygame.K_n]:
    #     if game_loop:
    #         game_loop = False
    #     else:
    #         game_loop = True
    if collision:
        collision = False
        # reset
        ship = Ship((0, 0, 0), (20, 20, 20))
        obstacles.clear()
        bullets.clear()
        particles.clear()
        scene.clear()
        timer2000ms.last_update = pygame.time.get_ticks()
        timer300ms.last_update = pygame.time.get_ticks()
        base_surface.blit(background_surf, (0, 0))
        # time.sleep(1.5)
        score = 0
        multiplier = 1

    collision = False

    # main game loop
    if game_loop:
        # particle gen
        '''if random.randint(1, 10) == 1:
            p = Particle((random.choice((-1, 1)) * random.randint(150, 180) * random.random(),
                          random.choice((-1, 1)) * random.randint(150, 180) * random.random(),
                          -150), color=WHITE_COLOR)
            particles.append(p)

        # particle updating
        for p in particles[:]:
            p.update(rendering_manager.view_matrix)
            rendering_manager.render_object(p)
            if p.center[2] > 40:
                particles.remove(p)'''

        # obstacle gen
        if timer2000ms.tick():
            gen_orientations = random.choices(obstacle_orientations, k=4)
            for orientation in gen_orientations:
                obstacle = copy.deepcopy(obstacle_template)
                obstacle.update_center(orientation)
                scene.append(obstacle)
                obstacles.append(obstacle)

        # obstacle updating
        for o in obstacles[:]:
            o.center[2] -= 12
            o.update_center(o.center)
            if collide(ship.model, o):
                collision = True
            if o.center[2] < -320:
                obstacles.remove(o)
                scene.remove(o)

        score += 1 * multiplier
        '''# bullet gen
        if timer300ms.tick():
            bullet = Bullet(ship.center, 7, OCEAN_COLOR, 0.8, 1)
            bullets.append(bullet)
            scene.append(bullet)

        # bullet updating
        for b in bullets[:]:
            b.update()
            if b.center[2] > 500:
                bullets.remove(b)
                scene.remove(b)'''

        # input
        if not is_chat_active:
            rendering_manager.camera.y = ship.center[1] + 100
            rendering_manager.camera.z = ship.center[2] - 320
        ship.update()

        # rendering
        base_surface.blit(background_surf, (0, 0))
        rendering_manager.update()

        for obj in scene:
            rendering_manager.render_object(obj)
        rendering_manager.render_no_backface_object(ship.model)
        rendering_manager.render_scene()

    # debug info
    # pos_text.update_text_str(
    #     f'x: {np.round(rendering_manager.camera.x, 4)} | y: {np.round(rendering_manager.camera.y, 4)}| z: {np.round(rendering_manager.camera.z, 4)}')
    # angles_text.update_text_str(
    #     f'yaw: {np.round(rendering_manager.camera.yaw, 4)} | pitch: {np.round(rendering_manager.camera.pitch, 4)}')
    # pos_text.text_blit(base_surface)
    # angles_text.text_blit(base_surface)
    score_text.update_text_str(f'Score: {score}')
    score_text.text_blit(base_surface)

    if is_chat_active:
        chat_text.update_text_str(f'chat: {chat_input}')
        base_surface.blit(chat_box, chat_text.rect)
        chat_text.text_blit(base_surface)

    elapsed_time = time.perf_counter() - start_time
    # mspt_text.update_text_str(f'mspt: {elapsed_time * 1000:.2f} | collision: {collision}')
    # mspt_text.text_blit(base_surface)

    # scaling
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
