import math
import numpy as np
import pygame
import sys
import time

from constants import *
import engine
import render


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


def camera_rotation(camera, sensitivity=DEFAULT_SENSITIVITY):
    dx, dy = pygame.mouse.get_rel()

    camera.yaw += dx * sensitivity / CAMERA_ROTATION_FACTOR
    camera.yaw %= 360
    if camera.yaw > 180:
        camera.yaw -= 360
    elif camera.yaw < -180:
        camera.yaw += 360

    camera.pitch -= dy * sensitivity / CAMERA_PITCH_SPEED_FACTOR
    camera.pitch = max(MIN_PITCH, min(MAX_PITCH, camera.pitch))

    pygame.mouse.set_pos(MOUSE_RESET_POS)


def camera_arduino_movement(camera, arduino):
    print(arduino.values)
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LCTRL]:
        velocity = SPRINT_VELOCITY
    else:
        velocity = NORMAL_VELOCITY

    if keys[pygame.K_d]:
        camera.x += math.sin(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
        camera.z += math.cos(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
    if keys[pygame.K_a]:
        camera.x -= math.sin(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
        camera.z -= math.cos(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
    if keys[pygame.K_w]:
        camera.x += math.sin(math.radians(camera.yaw)) * velocity
        camera.z += math.cos(math.radians(camera.yaw)) * velocity
    if keys[pygame.K_s]:
        camera.x -= math.sin(math.radians(camera.yaw)) * velocity
        camera.z -= math.cos(math.radians(camera.yaw)) * velocity
    if keys[pygame.K_SPACE]:
        camera.y += Y_AXIS_MOVEMENT_SPEED
    if keys[pygame.K_LSHIFT]:
        camera.y -= Y_AXIS_MOVEMENT_SPEED
    if arduino.values[0] > ARDUINO_THRESHOLD:
        camera.y += ARDUINO_Y_AXIS_MOVEMENT_SPEED


def camera_movement(camera):
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LCTRL]:
        velocity = SPRINT_VELOCITY
    else:
        velocity = NORMAL_VELOCITY

    if keys[pygame.K_d]:
        camera.x += math.sin(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
        camera.z += math.cos(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
    if keys[pygame.K_a]:
        camera.x -= math.sin(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
        camera.z -= math.cos(math.radians(SIDEWAYS_MOVEMENT_ANGLE + camera.yaw)) * velocity / MOVEMENT_SPEED_DIVISOR
    if keys[pygame.K_w]:
        camera.x += math.sin(math.radians(camera.yaw)) * velocity
        camera.z += math.cos(math.radians(camera.yaw)) * velocity
    if keys[pygame.K_s]:
        camera.x -= math.sin(math.radians(camera.yaw)) * velocity
        camera.z -= math.cos(math.radians(camera.yaw)) * velocity
    if keys[pygame.K_SPACE]:
        camera.y += Y_AXIS_MOVEMENT_SPEED
    if keys[pygame.K_LSHIFT]:
        camera.y -= Y_AXIS_MOVEMENT_SPEED


class Text:
    def __init__(self, string=DEFAULT_TEXT_STRING, font_size=DEFAULT_FONT_SIZE, color=DEFAULT_TEXT_COLOR, topleft_pos=DEFAULT_TEXT_TOPLEFT, change_center=DEFAULT_TEXT_CHANGE_CENTER):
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
    builder = engine.ObjectScaffold()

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
    pos_text = Text(DEBUG_POS_TEXT, color=PURPLE_COLOR, topleft_pos=DEBUG_POS_TEXT_POS, font_size=DEBUG_FONT_SIZE)
    angles_text = Text(DEBUG_ANGLES_TEXT, color=PURPLE_COLOR, topleft_pos=DEBUG_ANGLES_TEXT_POS, font_size=DEBUG_FONT_SIZE)
    mspt_text = Text(DEBUG_MSPT_TEXT, color=PURPLE_COLOR, topleft_pos=DEBUG_MSPT_TEXT_POS, font_size=DEBUG_FONT_SIZE)

    chat_text = Text(EMPTY_STRING, color=GRAY_COLOR, topleft_pos=CHAT_TEXT_POS, font_size=DEBUG_FONT_SIZE)
    chat_box = pygame.Surface((CHAT_BOX_WIDTH, chat_text.surf.get_height()))
    chat_box.fill(LIGHT_GRAY_COLOR)

    scene = []

    cube5 = engine.ObjectConstructor.construct_cube(builder, DEFAULT_CUBE_EDGE_LENGTH, (0, 0, 0), GRAY_COLOR)
    cube6 = engine.ObjectConstructor.construct_cube(builder, DEFAULT_CUBE_EDGE_LENGTH, (50, 0, 0), OCEAN_COLOR)
    cube7 = engine.ObjectConstructor.construct_cube(builder, DEFAULT_CUBE_EDGE_LENGTH, (0, 50, 0), PURPLE_COLOR)
    cube8 = engine.ObjectConstructor.construct_cube(builder, DEFAULT_CUBE_EDGE_LENGTH, (0, 0, 50), PINK_COLOR)
    cube9 = engine.ObjectConstructor.construct_cube(builder, DEFAULT_CUBE_EDGE_LENGTH, (0, 0, 70), PINK_COLOR)
    cube10 = engine.ObjectConstructor.construct_cube(builder, DEFAULT_CUBE_EDGE_LENGTH, (0, 0, 90), PINK_COLOR)
    cube11 = engine.ObjectConstructor.construct_cube(builder, DEFAULT_CUBE_EDGE_LENGTH, (0, 0, 110), PINK_COLOR)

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
                        pygame.mouse.set_pos(MOUSE_RESET_POS)
                        pygame.mouse.get_rel()
                        chat_input = EMPTY_STRING
                    else:
                        window = False
                if event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((screen_width, screen_height), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode(DEFAULT_SCREEN_SIZE)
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
            f'x: {np.round(rendering_manager.camera.x, ROUNDING_PRECISION)} | y: {np.round(rendering_manager.camera.y, ROUNDING_PRECISION)}| z: {np.round(rendering_manager.camera.z, ROUNDING_PRECISION)}')
        angles_text.update_text_str(
            f'yaw: {np.round(rendering_manager.camera.yaw, ROUNDING_PRECISION)} | pitch: {np.round(rendering_manager.camera.pitch, ROUNDING_PRECISION)}')
        pos_text.text_blit(base_surface)
        angles_text.text_blit(base_surface)

        if is_chat_active:
            chat_text.update_text_str(f'chat: {chat_input}')
            base_surface.blit(chat_box, chat_text.rect)
            chat_text.text_blit(base_surface)

        elapsed_time = time.perf_counter() - start_time
        mspt_text.update_text_str(f'mspt: {elapsed_time * MSPT_MULTIPLIER:.2f}')
        mspt_text.text_blit(base_surface)

        if fullscreen:
            scaled_surface = pygame.transform.scale(base_surface, (screen_width, screen_height))
            screen.blit(scaled_surface, (0, 0))
        else:
            scaled_surface = pygame.transform.scale(base_surface, DEFAULT_SCREEN_SIZE)
            screen.blit(scaled_surface, (0, 0))

        pygame.display.flip()
        clock.tick(TARGET_FPS)

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
