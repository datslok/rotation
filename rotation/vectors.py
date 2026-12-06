"""Small vector helpers for 2D, used everywhere a torque or an angular momentum is computed."""


# In 2D the cross product of two vectors is a number: the z part of the 3D one. Works on single vectors (2,) and
# row by row on arrays (N, 2).
def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
