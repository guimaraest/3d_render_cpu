import math
import pygame
import sys
import numpy as np
'''

class Camera:
    def __init__(self, fov, x, y, z, yaw, pitch):
        self.fov = fov
        self.x = x
        self.y = y
        self.z = z
        self.yaw = yaw
        self.pitch = pitch

    def viewing_frustum(self):
        pass

    def matrix_update(self):
        radians_yaw = math.radians(self.yaw)
        radians_pitch = math.radians(self.pitch)
        self.rotation_matrix = np.array(  # 4x4
            [[math.cos(-radians_yaw),
              math.cos(90 - radians_yaw) * math.cos(radians_pitch),
              math.cos(radians_yaw) * math.cos(90 - radians_pitch),
              0],
             [math.sin(-radians_yaw),
              math.sin(90 - radians_yaw) * math.cos(radians_pitch),
              math.sin(radians_yaw) * math.cos(90 - radians_pitch),
              0],
             [0,
              math.sin(90 - radians_pitch),
              math.sin(radians_pitch),
              0],
             [0, 0, 0, 1]])

        self.translation_matrix = np.array(
            [[1, 0, 0, self.x],
             [0, 1, 0, self.y],
             [0, 0, 1, self.z],
             [0, 0, 0, 1]])

camera1 = Camera(fov=90, x=10, y=10, z=10, yaw=0, pitch=0)
camera1.matrix_update()
x = camera1.rotation_matrix
y = camera1.translation_matrix
z = y @ x
print(z)
'''


'''self.rotation_matrix = np.array(  # 4x4
            [[math.cos(-radians_yaw), math.cos(90 - radians_yaw) * math.cos(radians_pitch),
              math.cos(radians_yaw) * math.cos(90 - radians_pitch),
              0],
             [math.sin(-radians_yaw),
              math.sin(90 - radians_yaw) * math.cos(radians_pitch),
              math.sin(radians_yaw) * math.cos(90 - radians_pitch),
              0],
             [0, math.sin(90 - radians_pitch), math.sin(radians_pitch), 0],
             [0, 0, 0, 1]])
             
             
             self.rotation_matrix = np.array(  # 4x4
            [[math.cos(-ryaw), math.cos(90 - ryaw) * math.cos(rpitch), math.cos(ryaw) * math.cos(90 - rpitch), 0],
             [math.sin(-ryaw), math.sin(90 - ryaw) * math.cos(rpitch), math.sin(ryaw) * math.cos(90 - rpitch), 0],
             [0, math.sin(90 - rpitch), math.sin(rpitch), 0],
             [0, 0, 0, 1]])'''