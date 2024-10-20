import math
import numpy as np


def yaw_matrix(yaw):
    """
    creates a 4x4 rotation matrix for yaw (rotation around the y-axis)

    :param yaw: the yaw angle in degrees
    :return: 4x4 yaw rotation matrix
    """
    yaw = np.radians(yaw)
    return np.array([[np.cos(yaw), 0, np.sin(yaw), 0],
                     [0, 1, 0, 0],
                     [-np.sin(yaw), 0, np.cos(yaw), 0],
                     [0, 0, 0, 1]])


def pitch_matrix(pitch):
    """
    creates a 4x4 rotation matrix for pitch (rotation around the x-axis)

    :param pitch: the pitch angle in degrees
    :return: 4x4 pitch rotation matrix
    """
    pitch = np.radians(pitch)
    return np.array([[1, 0, 0, 0],
                     [0, np.cos(pitch), -np.sin(pitch), 0],
                     [0, np.sin(pitch), np.cos(pitch), 0],
                     [0, 0, 0, 1]])


def roll_matrix(roll):
    """
    creates a 4x4 rotation matrix for roll (rotation around the z-axis)

    :param roll: the roll angle in degrees
    :return: 4x4 roll rotation matrix
    """
    roll = np.radians(roll)
    return np.array([[np.cos(roll), -np.sin(roll), 0, 0],
                     [np.sin(roll), np.cos(roll), 0, 0],
                     [0, 0, 1, 0],
                     [0, 0, 0, 1]])


def translation_matrix(x, y, z):
    """
    creates a 4x4 translation matrix

    :param x: translation in the x direction
    :param y: translation in the y direction
    :param z: translation in the z direction
    :return: 4x4 translation matrix
    """
    return np.array([[1, 0, 0, x],
                     [0, 1, 0, y],
                     [0, 0, 1, z],
                     [0, 0, 0, 1]])


def transformation_matrix(yaw=0, pitch=0, roll=0, x=0, y=0, z=0):
    """
    creates a 4x4 transformation matrix that combines yaw, pitch, roll rotations and translation

    :param yaw: the yaw angle in degrees (rotation around y-axis)
    :param pitch: the pitch angle in degrees (rotation around x-axis)
    :param roll: the roll angle in degrees (rotation around z-axis)
    :param x: translation in the x direction
    :param y: translation in the y direction
    :param z: translation in the z direction
    :return: 4x4 transformation matrix
    """
    rotation = yaw_matrix(yaw) @ pitch_matrix(pitch) @ roll_matrix(roll)
    translation = translation_matrix(x, y, z)
    return translation @ rotation
