import math
import numpy as np
import pygame
import sys
import engine
import render
import time

WHITE_COLOR = (245, 249, 230)
PINK_COLOR = (221, 200, 196)
LIGHT_GRAY_COLOR = (205, 209, 190)
GRAY_COLOR = (70, 70, 70)
OCEAN_COLOR = (67, 188, 205)
PURPLE_COLOR = (102, 46, 155)
BLACK_COLOR = (20, 18, 4)
FIXED_WIDTH, FIXED_HEIGHT = 1600, 900
FOV = 90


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
    print(arduino.values)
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
            self.font = pygame.font.Font('assets/Outfit-Light.ttf', self.font_size)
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


def main():
    # setup
    pygame.init()

    clock = pygame.time.Clock()
    base_surface = pygame.Surface((FIXED_WIDTH, FIXED_HEIGHT))
    pygame.mouse.set_visible(False)

    rendering_manager = render.Render(FOV, base_surface, FIXED_WIDTH, FIXED_HEIGHT)
    builder = engine.ObjectBuilder()

    info = pygame.display.Info()
    screen_width = info.current_w
    screen_height = info.current_h

    fullscreen = False
    screen = pygame.display.set_mode((800, 450))

    window = True

    # chat commands
    chat_input = ''
    is_chat_active = False

    # debug info
    pos_text = Text('x | y | z', color=PURPLE_COLOR, topleft_pos=(10, 10), font_size=25)
    angles_text = Text('yaw | pitch', color=PURPLE_COLOR, topleft_pos=(10, 35), font_size=25)
    mspt_text = Text('mspt', color=PURPLE_COLOR, topleft_pos=(10, 60), font_size=25)

    chat_text = Text('', color=GRAY_COLOR, topleft_pos=(0, 840), font_size=25)
    chat_box = pygame.Surface((750, chat_text.surf.get_height()))
    chat_box.fill(LIGHT_GRAY_COLOR)

    scene = []

    cube5 = engine.SolidConstructor.construct_cube(builder, 10, (0, 0, 0), GRAY_COLOR)
    cube6 = engine.SolidConstructor.construct_cube(builder, 10, (50, 0, 0), OCEAN_COLOR)
    cube7 = engine.SolidConstructor.construct_cube(builder, 10, (0, 50, 0), PURPLE_COLOR)
    cube8 = engine.SolidConstructor.construct_cube(builder, 10, (0, 0, 50), PINK_COLOR)
    cube9 = engine.SolidConstructor.construct_cube(builder, 10, (0, 0, 70), PINK_COLOR)
    cube10 = engine.SolidConstructor.construct_cube(builder, 10, (0, 0, 90), PINK_COLOR)
    cube11 = engine.SolidConstructor.construct_cube(builder, 10, (0, 0, 110), PINK_COLOR)

    scene.append(cube5)
    scene.append(cube6)
    scene.append(cube7)
    scene.append(cube8)
    scene.append(cube9)
    scene.append(cube10)
    scene.append(cube11)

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

        base_surface.fill(WHITE_COLOR)
        rendering_manager.update()
        if not is_chat_active:
            camera_movement(rendering_manager.camera)
            camera_rotation(rendering_manager.camera)

        for cube in scene:
            rendering_manager.render_object(cube)
        rendering_manager.render_scene()

        pos_text.update_text_str(
            f'x: {np.round(rendering_manager.camera.x, 4)} | y: {np.round(rendering_manager.camera.y, 4)}| z: {np.round(rendering_manager.camera.z, 4)}')
        angles_text.update_text_str(
            f'yaw: {np.round(rendering_manager.camera.yaw, 4)} | pitch: {np.round(rendering_manager.camera.pitch, 4)}')
        pos_text.text_blit(base_surface)
        angles_text.text_blit(base_surface)

        if is_chat_active:
            chat_text.update_text_str(f'chat: {chat_input}')
            base_surface.blit(chat_box, chat_text.rect)
            chat_text.text_blit(base_surface)

        elapsed_time = time.perf_counter() - start_time
        mspt_text.update_text_str(f'mspt: {elapsed_time * 1000:.2f}')
        mspt_text.text_blit(base_surface)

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
