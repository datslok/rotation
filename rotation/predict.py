"""What the derivation predicts, each formula in one function, so a figure's prediction line and a test's expected
value come from the same place (docs/THEORY.md, "Predictions the simulations test").
"""

import numpy as np

from rotation import forces, measure, modes
from rotation.vectors import cross, rotate

# Newton's method stops once a step moves the length by less than this many roundings of it.
NEWTON_ROUNDINGS = 4.0
NEWTON_MOST_STEPS = 100


# The spin a short impulse J gives, once the body turns together: ω = J·d / I, the lever arm's cross product with J
# being the angular momentum it puts in.
def omega_from_impulse(lever, J, I):
    return cross(lever, J) / I


# Newton's ideal rigid body after an impulse J on one particle: it slides at J / M and turns at J·d / I from the
# instant of the push, every distance kept. An idealisation, the limit of ever-stiffer springs with no speed limit,
# drawn beside the simulations for comparison (docs/SHOWING.md, "three universes"); never a result.
def rigid_body_after_impulse(rest, masses, pushed, J, t):
    centre = measure.centre_of_mass(rest, masses)
    offsets = rest - centre
    omega = omega_from_impulse(offsets[pushed], J, measure.moment_of_inertia(rest, masses))
    return centre + J / np.sum(masses) * t + rotate(offsets, omega * t)


# How fast each particle of that rigid body moves the instant it is pushed: J / M + ω × offset.
def rigid_velocities_after_impulse(rest, masses, pushed, J):
    offsets = rest - measure.centre_of_mass(rest, masses)
    omega = omega_from_impulse(offsets[pushed], J, measure.moment_of_inertia(rest, masses))
    return J / np.sum(masses) + omega * np.stack([-offsets[:, 1], offsets[:, 0]], axis=1)


# The pull in each bond of a body spinning steadily at ω, positive when it pulls, in the limit of ever-stiffer springs.
# Each particle needs the force m ω² a towards the centre, a its offset from it, and a small displacement u makes the
# springs push back with −K u, so K u = m ω² a. The stretch falls as 1 / k and the force k × stretch doesn't depend on
# k, so it is the rigid body's too. Rigidity alone wouldn't settle it: the lattice has more bonds than it needs, and
# many sets of forces balance. Least squares leaves out the three rigid motions, which stretch nothing.
def steady_spin_forces(positions, masses, bonds, omega, k):
    offsets = positions - measure.centre_of_mass(positions, masses)
    load = (omega ** 2 * masses[:, None] * offsets).reshape(-1)
    displacement = np.linalg.lstsq(modes.stiffness_matrix(positions, bonds, k), load, rcond=None)[0].reshape(-1, 2)
    along = forces.bond_vectors(positions, bonds) / forces.bond_lengths(positions, bonds)[:, None]
    return k * np.sum(along * (displacement[bonds[:, 1]] - displacement[bonds[:, 0]]), axis=1)


def reduced_mass(masses):
    return masses[0] * masses[1] / (masses[0] + masses[1])


# A spinning dumbbell stretches until its spring pulls each mass round its circle: k (ℓ − ℓ₀) = μ ω² ℓ, with
# L = μ ℓ² ω fixed, so k (ℓ − ℓ₀) ℓ³ = L² / μ (docs/SHOWING.md, simulation 1). That quartic is solved by Newton's
# method from the rest length: the left side is convex past ℓ₀, so the first step overshoots and the rest come back
# down to the root, the same steps every run.
def dumbbell_settled_length(L, masses, k, rest):
    target = L ** 2 / reduced_mass(masses)
    length = rest
    for _ in range(NEWTON_MOST_STEPS):
        mismatch = k * (length - rest) * length ** 3 - target
        slope = k * (4.0 * length ** 3 - 3.0 * rest * length ** 2)
        change = mismatch / slope
        length -= change
        if abs(change) <= NEWTON_ROUNDINGS * np.finfo(float).eps * length:
            return length
    raise ArithmeticError("the dumbbell's settled length did not converge")


# The settled ω, L / I with I = μ ℓ² of the stretched shape: below the rest shape's J·d / I.
def dumbbell_settled_omega(L, masses, k, rest):
    length = dumbbell_settled_length(L, masses, k, rest)
    return L / (reduced_mass(masses) * length ** 2)


# The force on a dumbbell's far mass just after one end is pushed sideways at speed v = J / m. The far mass hasn't
# moved yet; the bond has tilted by about vt / ℓ and stretched by about v²t² / (2ℓ), so the spring pulls along the
# rod with k v²t² / (2ℓ), and sideways only through the tilt, k v³t³ / (2ℓ²). Valid for t well below √(m/k), and
# while the dashpot has barely slowed the stretch. Returns (along, sideways): along the rod towards the pushed mass,
# sideways in the push's direction.
def dumbbell_far_force_early(J, m_pushed, k, length, t):
    v = J / m_pushed
    along = k * v ** 2 * t ** 2 / (2.0 * length)
    sideways = k * v ** 3 * t ** 3 / (2.0 * length ** 2)
    return along, sideways
