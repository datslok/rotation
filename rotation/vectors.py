"""Small vector helpers for 2D, used everywhere a torque or an angular momentum is computed, or a body is turned."""

import numpy as np


# In 2D the cross product of two vectors is a number: the z part of the 3D one. Works on single vectors (2,) and
# row by row on arrays (N, 2).
def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


# Turns vectors anticlockwise by an angle, single (2,) or row by row (N, 2).
def rotate(v, angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1]], axis=-1)


# Vectors turned a quarter turn anticlockwise, exactly: the way a point at offset v moves when its body turns.
def sideways(v):
    return np.stack([-v[..., 1], v[..., 0]], axis=-1)
