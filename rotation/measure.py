"""What the simulations measure: centre of mass, momentum P, angular momentum L and moment of inertia I (both about
the centre of mass), the best-fit slide and turn, and the energy split into rigid and wobble (docs/THEORY.md).

Every function takes whichever particles it is given, so the far end's own slide and turn is the same fit on its
patch alone (lattice.last_columns).
"""

import numpy as np

from rotation import forces
from rotation.vectors import cross


def centre_of_mass(positions, masses):
    return np.sum(masses[:, None] * positions, axis=0) / np.sum(masses)


def momentum(velocities, masses):
    return np.sum(masses[:, None] * velocities, axis=0)


def angular_momentum(positions, velocities, masses):
    offsets = positions - centre_of_mass(positions, masses)
    return np.sum(masses * cross(offsets, velocities))


def moment_of_inertia(positions, masses):
    offsets = positions - centre_of_mass(positions, masses)
    return np.sum(masses * np.sum(offsets ** 2, axis=1))


# The slide V and turn ω that best match the velocities, by least squares weighted by mass: minimise
# Σ m |v − V − ω ẑ × d|², d the offset from the centre of mass. Setting the derivatives to zero, and using Σ m d = 0,
# gives V = P / M and ω = L / I exactly, so no solver is needed. That is also why the whole body's ω is L / I at
# every instant, the push's L counted at once (docs/THEORY.md, the far end's ω).
def rigid_fit(positions, velocities, masses):
    V = momentum(velocities, masses) / np.sum(masses)
    omega = angular_momentum(positions, velocities, masses) / moment_of_inertia(positions, masses)
    return V, omega


def kinetic_energy(velocities, masses):
    return 0.5 * np.sum(masses * np.sum(velocities ** 2, axis=1))


def spring_energy(positions, bonds, rest, k):
    stretch = forces.bond_lengths(positions, bonds) - rest
    return 0.5 * k * np.sum(stretch ** 2)


# The kinetic energy of the best-fit slide and turn: ½ M V² + ½ I ω².
def rigid_energy(positions, velocities, masses):
    V, omega = rigid_fit(positions, velocities, masses)
    return 0.5 * np.sum(masses) * np.sum(V ** 2) + 0.5 * moment_of_inertia(positions, masses) * omega ** 2


# Everything that is not the rigid slide and turn: the rest of the kinetic energy, and all the springs'. "Settled"
# is this below 1e-6 of the energy the push put in (docs/THEORY.md).
def wobble_energy(positions, velocities, masses, bonds, rest, k):
    total = kinetic_energy(velocities, masses) + spring_energy(positions, bonds, rest, k)
    return total - rigid_energy(positions, velocities, masses)
