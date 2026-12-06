"""What several test files need, in one place (the add-test skill): momentum and angular momentum, computed here
directly so the tests don't lean on the measurements they will later check."""

import numpy as np

from rotation.vectors import cross


def momentum(velocities, masses):
    return np.sum(masses[:, None] * velocities, axis=0)


# About the origin: kept by any central force, whatever the momentum, so it serves for every conservation check.
def angular_momentum(positions, velocities, masses):
    return np.sum(masses * cross(positions, velocities))


def centre_of_mass(positions, masses):
    return np.sum(masses[:, None] * positions, axis=0) / np.sum(masses)


# About the centre of mass: the origin's L minus the part from the body moving as a whole, R × P.
def angular_momentum_about_centre(positions, velocities, masses):
    whole_body = cross(centre_of_mass(positions, masses), momentum(velocities, masses))
    return angular_momentum(positions, velocities, masses) - whole_body
