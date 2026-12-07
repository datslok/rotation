"""What the derivation predicts, each formula in one function, so a figure's prediction line and a test's expected
value come from the same place (docs/THEORY.md, "Predictions the simulations test").
"""

import numpy as np

from rotation import forces, measure, modes
from rotation.vectors import cross, rotate, sideways

# Newton's method stops once a step moves the length by less than this many roundings of it.
NEWTON_ROUNDINGS = 4.0
NEWTON_MOST_STEPS = 100
# How many times omega_from_modes works out at once: 2000 × the rod's 480 modes is 8 MB an array.
TIMES_PER_BLOCK = 2000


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
    return J / np.sum(masses) + omega * sideways(offsets)


# The pull in each bond, positive when it pulls, when the springs alone balance a load on every particle. A small
# displacement u makes them push back with −K u, so K u = load. The load must have no net force or torque, as springs
# can't balance those. Adding the three rigid motions as if they were stiff makes the matrix solvable, and as the load
# doesn't push along them, they stay 0 and change nothing.
def balancing_pulls(positions, bonds, load, k):
    offsets = positions - np.mean(positions, axis=0)
    rigid = np.zeros((2 * len(positions), modes.RIGID_MOTIONS))
    rigid[0::2, 0] = 1.0
    rigid[1::2, 1] = 1.0
    rigid[:, 2] = sideways(offsets).reshape(-1)
    rigid /= np.linalg.norm(rigid, axis=0)
    stiffness = modes.stiffness_matrix(positions, bonds, k) + k * rigid @ rigid.T
    displacement = np.linalg.solve(stiffness, load.reshape(-1)).reshape(-1, 2)
    along = forces.bond_vectors(positions, bonds) / forces.bond_lengths(positions, bonds)[:, None]
    return k * np.sum(along * (displacement[bonds[:, 1]] - displacement[bonds[:, 0]]), axis=1)


# The pull in each bond of a body spinning steadily at ω, positive when it pulls, in the limit of ever-stiffer springs.
# Each particle needs the force m ω² a towards the centre, a its offset from it, so the springs balance m ω² a. The
# stretch falls as 1 / k and the force k × stretch doesn't depend on k, so it is the rigid body's too. Rigidity alone
# wouldn't settle it: the lattice has more bonds than it needs, and many sets of forces balance.
def steady_spin_forces(positions, masses, bonds, omega, k):
    offsets = positions - measure.centre_of_mass(positions, masses)
    return balancing_pulls(positions, bonds, omega ** 2 * masses[:, None] * offsets, k)


# Each bond's strain while an outside push (a force on each particle, with no net force) spins a body up so slowly that
# it has stopped wobbling. The whole body turns with α = τ / I, so a particle needs the force m α × a, and the springs
# make up what the push doesn't give it. The stretch from spinning, which grows as ω², is left out.
def slow_spin_up_strains(positions, masses, bonds, push, k):
    offsets = positions - measure.centre_of_mass(positions, masses)
    alpha = np.sum(cross(offsets, push)) / measure.moment_of_inertia(positions, masses)
    load = push - alpha * masses[:, None] * sideways(offsets)
    return balancing_pulls(positions, bonds, load, k) / (k * forces.bond_lengths(positions, bonds))


# The same for a smooth disc pushed evenly round its rim: the shear strain there, αR² / 8v_T², with the triangular
# lattice's shear speed, v_T² = 3k / 8m at m = 1 (docs/research/MINIMUM_STRAIN.md, route C).
def smooth_disc_strain(alpha, radius, k):
    return alpha * radius ** 2 / (8.0 * (3.0 * k / 8.0))


# The brief's line, αR² / 2v² with the fastest sound, v_L² = 9k / 8m at m = 1: the far side can't know yet. On a wheel
# it is no floor for slow pushes (docs/research/MINIMUM_STRAIN.md, "The wheel").
def briefs_strain(alpha, radius, k):
    return alpha * radius ** 2 / (2.0 * (9.0 * k / 8.0))


# How a mode's speed goes after a kick of 1, for each time (rows) and mode (columns): ẍ + (c/k) ω² ẋ + ω² x = 0 with
# x = 0 and ẋ = 1 at the start (docs/METHOD.md, "Two times"). A slow mode swings as it dies, a fast one creeps back,
# and a rigid motion, ω = 0, keeps its speed for good.
def damped_mode_speeds(squared_frequencies, c_over_k, times):
    t = times[:, None]
    half_rates = c_over_k * squared_frequencies / 2.0
    gap = half_rates ** 2 - squared_frequencies
    root = np.sqrt(np.abs(gap))
    # np.sinc(x) is sin(πx) / πx, which holds at ω = 0 and at critical damping, where the root is 0.
    swinging = np.exp(-half_rates * t) * (np.cos(root * t) - half_rates * t * np.sinc(root * t / np.pi))
    creeping = gap > 0.0
    fast = half_rates[creeping] + root[creeping]
    slow = squared_frequencies[creeping] / fast
    speeds = swinging
    speeds[:, creeping] = (fast * np.exp(-fast * t) - slow * np.exp(-slow * t)) / (fast - slow)
    return speeds


# Every particle's velocity at each time after a small push, from the modes alone, with no time step: the push is
# split into modes, each goes its own way, and they are added up again. Exact for small motions.
def velocities_from_modes(rest, start_velocities, masses, bonds, k, c, times):
    squared_frequencies, shapes = modes.all_modes(rest, masses, bonds, k)
    root_masses = np.sqrt(np.repeat(masses, 2))
    shares = shapes.T @ (root_masses * start_velocities.reshape(-1))
    speeds = damped_mode_speeds(squared_frequencies, c / k, times) * shares
    return (speeds @ shapes.T / root_masses).reshape(len(times), len(rest), 2)


# The spin of the chosen particles alone, from the modes: their best-fit turn is linear in the velocities, so each
# mode has its own share of it. The times go in blocks, so a long stretch of them doesn't fill the memory.
def omega_from_modes(rest, start_velocities, masses, bonds, k, c, times, chosen):
    squared_frequencies, shapes = modes.all_modes(rest, masses, bonds, k)
    root_masses = np.sqrt(np.repeat(masses, 2))
    shares = shapes.T @ (root_masses * start_velocities.reshape(-1))
    mode_velocities = (shapes / root_masses[:, None]).T.reshape(-1, len(rest), 2)
    spins = shares * [measure.rigid_fit(rest[chosen], velocities[chosen], masses[chosen])[1]
                      for velocities in mode_velocities]
    return np.concatenate([damped_mode_speeds(squared_frequencies, c / k, times[first:first + TIMES_PER_BLOCK]) @ spins
                           for first in range(0, len(times), TIMES_PER_BLOCK)])


# How far the chosen particles' spin is from the rigid body's, L / I, while a force pushes and after: the wobbling
# modes' part of it, from the modes alone, exact for small motions. `force` is every particle's force at strength 1, and
# its strength over time is a sum of size · exp(rate · t), complex rates allowed, from t = 0 until `duration`.
# A kick leaves a mode the speed (s₁ exp(s₁t) − s₂ exp(s₂t)) / (s₁ − s₂), with s₁ and s₂ the roots of
# s² + (c/k) ω² s + ω² = 0, and a force is a kick at every moment, so each term's integral is worked out in closed form.
def spin_gap_from_modes(rest, force, masses, bonds, k, c, times, chosen, terms, duration):
    squared_frequencies, shapes = modes.all_modes(rest, masses, bonds, k)
    squared, shapes = squared_frequencies[modes.RIGID_MOTIONS:], shapes[:, modes.RIGID_MOTIONS:]
    root_masses = np.sqrt(np.repeat(masses, 2))
    shares = shapes.T @ (force.reshape(-1) / root_masses)
    spins = shares * [measure.rigid_fit(rest[chosen], velocities[chosen], masses[chosen])[1]
                      for velocities in (shapes / root_masses[:, None]).T.reshape(-1, len(rest), 2)]
    half_rates = c / k * squared / 2.0
    fast = -half_rates - np.sqrt(half_rates ** 2 - squared + 0j)
    # The two roots multiply to ω², which keeps the digits a difference would lose.
    slow = squared / fast
    t = times[:, None]
    pushed_for = np.minimum(t, duration)
    speeds = np.zeros((len(times), len(squared)), dtype=complex)
    for root, sign in ((slow, 1.0), (fast, -1.0)):
        for size, rate in terms:
            speeds += (sign * size * root * (np.exp(rate * pushed_for + root * (t - pushed_for)) - np.exp(root * t))
                       / (rate - root))
    return (speeds / (slow - fast)).real @ spins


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
