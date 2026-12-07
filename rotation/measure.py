"""What the simulations measure: centre of mass, momentum P, angular momentum L and moment of inertia I (both about
the centre of mass), the best-fit slide and turn, the kinetic energy split into rigid and wobble, and when the
wobble has settled (docs/METHOD.md).

Every function takes whichever particles it is given, so the far end's own slide and turn is the same fit on its
patch alone (lattice.last_columns).
"""

import numpy as np

from rotation import forces
from rotation.vectors import cross, rotate

# Settled: the wobble energy below this fraction of the energy the push put in, for half the slowest wobble's period
# (docs/METHOD.md, "Settled").
SETTLED_FRACTION = 1e-9


def centre_of_mass(positions, masses):
    return np.sum(masses[:, None] * positions, axis=0) / np.sum(masses)


def momentum(velocities, masses):
    return np.sum(masses[:, None] * velocities, axis=0)


def angular_momentum_about(point, positions, velocities, masses):
    return np.sum(masses * cross(positions - point, velocities))


def angular_momentum(positions, velocities, masses):
    return angular_momentum_about(centre_of_mass(positions, masses), positions, velocities, masses)


def moment_of_inertia(positions, masses):
    offsets = positions - centre_of_mass(positions, masses)
    return np.sum(masses * np.sum(offsets ** 2, axis=1))


# The slide V and turn ω that best match the velocities, by least squares weighted by mass: minimise
# Σ m |v − V − ω ẑ × d|², d the offset from the centre of mass. Setting the derivatives to zero, and using Σ m d = 0,
# gives V = P / M and ω = L / I exactly, so no solver is needed. That is also why the whole body's ω is L / I at
# every instant, the push's L counted at once (docs/METHOD.md, the far end's ω).
def rigid_fit(positions, velocities, masses):
    V = momentum(velocities, masses) / np.sum(masses)
    omega = angular_momentum(positions, velocities, masses) / moment_of_inertia(positions, masses)
    return V, omega


# How far a body has slid and turned from its rest shape, by least squares weighted by mass: the shift of the centre
# of mass, and the angle that best lines the rest offsets a up with today's b. Minimising Σ m |b − R(θ) a|² gives
# tan θ = Σ m (a × b) / Σ m (a · b), so again no solver. A deformation with no turn in it, such as an even stretch,
# leaves the angle alone.
def best_fit_turn(rest, positions, masses):
    rest_centre = centre_of_mass(rest, masses)
    centre = centre_of_mass(positions, masses)
    a = rest - rest_centre
    b = positions - centre
    angle = np.arctan2(np.sum(masses * cross(a, b)), np.sum(masses * np.sum(a * b, axis=1)))
    return centre - rest_centre, angle


# How bent a triangular lattice is at each particle: √2 times the root mean square strain of its own bonds. An even
# shear e strains a bond at angle φ by e sin 2φ, and over the lattice's three directions the squares average e² / 2, so
# this gives e back however the shear is turned. On the edge some directions are missing, and it is only rough.
def local_bend(n_particles, bonds, strains):
    squares = np.bincount(bonds.ravel(), weights=np.repeat(strains ** 2, 2), minlength=n_particles)
    return np.sqrt(2.0 * squares / np.bincount(bonds.ravel(), minlength=n_particles))


# How far each particle is from where the best-fit slide and turn alone would put it, seen in the body's own frame:
# what is left of the motion once the rigid part is taken out.
def deformation(rest, positions, masses):
    _, angle = best_fit_turn(rest, positions, masses)
    offsets = positions - centre_of_mass(positions, masses)
    return rotate(offsets, -angle) - (rest - centre_of_mass(rest, masses))


# A rod's strain along its length, split slice by slice into stretching and bending: across each slice the strain is
# fitted by stretch + curvature · y, y the height above the middle. What top and bottom do alike is the stretch, what
# they do oppositely the bend. Read from the bonds along the rows; odd rows sit half a spacing along, so each row is
# read at the same places by interpolation. Returns the places x, the stretch and the curvature there.
def stretch_and_bend(rest, bonds, strains):
    ends = rest[bonds]
    centres = ends.mean(axis=1)
    along = np.abs(ends[:, 1, 1] - ends[:, 0, 1]) < 0.1
    rows = np.unique(rest[:, 1])
    row_bonds = [np.flatnonzero(along & (np.abs(centres[:, 1] - height) < 0.1)) for height in rows]
    first = max(centres[row, 0].min() for row in row_bonds)
    last = min(centres[row, 0].max() for row in row_bonds)
    x = np.arange(first, last + 0.25, 0.5)
    # A row's bonds are listed left to right (lattice.triangular_rod_bonds), as np.interp needs.
    profile = np.array([np.interp(x, centres[row, 0], strains[row]) for row in row_bonds])
    y = rows - np.mean(rows)
    return x, np.mean(profile, axis=0), y @ profile / np.sum(y ** 2)


def kinetic_energy(velocities, masses):
    return 0.5 * np.sum(masses * np.sum(velocities ** 2, axis=1))


def spring_energy(positions, bonds, rest, k):
    stretch = forces.bond_lengths(positions, bonds) - rest
    return 0.5 * k * np.sum(stretch ** 2)


# The kinetic energy of the best-fit slide and turn: ½ M V² + ½ I ω².
def rigid_energy(positions, velocities, masses):
    V, omega = rigid_fit(positions, velocities, masses)
    return 0.5 * np.sum(masses) * np.sum(V ** 2) + 0.5 * moment_of_inertia(positions, masses) * omega ** 2


# The kinetic energy the rigid slide and turn don't account for: the brief's split of the kinetic energy. The springs'
# energy is left out on purpose: a spinning body holds a steady stretch that never decays, so counting it would set a
# floor the wobble never gets under (docs/METHOD.md, "Settled").
def wobble_energy(positions, velocities, masses):
    return kinetic_energy(velocities, masses) - rigid_energy(positions, velocities, masses)


# "Settled" is the wobble energy below the line and staying there for a wait (docs/METHOD.md). Carried from check to
# check: the time the wobble went below and stayed below, or None while it is above. The kinetic wobble swaps with
# the springs' energy and dips near zero twice a period, so a single dip must not count.
def time_below_line(below_since, t, wobble, line):
    if wobble >= line:
        return None
    if below_since is None:
        return t
    return below_since


# The spin of the chosen particles alone, in every frame of a run: their own best-fit turn.
def omegas(frames, velocities, masses, chosen):
    return np.array([rigid_fit(positions[chosen], speeds[chosen], masses[chosen])[1]
                     for positions, speeds in zip(frames, velocities)])


# The last time the values are more than `band` from the target, which is what "spun up" means (docs/METHOD.md, "Two
# times"). None if they end outside the band: not there yet.
def last_time_outside(times, values, target, band):
    outside = np.flatnonzero(np.abs(values - target) > band)
    if len(outside) == 0:
        return times[0]
    if outside[-1] == len(times) - 1:
        return None
    return times[outside[-1]]
