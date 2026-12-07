"""Springs and dashpots along bonds: every internal force is central (docs/THEORY.md).

Each spring pulls with k (ℓ − ℓ₀) along its bond, ℓ its length and ℓ₀ its rest length, one k for the whole body.
Dashpots are not a force here but a kick: the integrator's splitting step, which slows each bond's stretching speed
exactly, with the positions held fixed (docs/research/INTEGRATOR.md, scheme C).
"""

import numpy as np


def bond_vectors(positions, bonds):
    return positions[bonds[:, 1]] - positions[bonds[:, 0]]


def bond_lengths(positions, bonds):
    return np.linalg.norm(bond_vectors(positions, bonds), axis=1)


# The lengths in the starting shape, so a body starts with no stress in it.
def rest_lengths(positions, bonds):
    return bond_lengths(positions, bonds)


# Positive when stretched, negative when squeezed; simulation 2 colours the rod by it.
def bond_strain(positions, bonds, rest):
    return bond_lengths(positions, bonds) / rest - 1.0


# Each bond pushes its two ends equally and oppositely along the line between them, so no bond adds force or torque.
# np.add.at adds the bonds in their listed order, so the sums round the same way every run (rule 10).
def spring_forces(positions, bonds, rest, k):
    gaps = bond_vectors(positions, bonds)
    lengths = np.linalg.norm(gaps, axis=1)
    pull = (k * (lengths - rest) / lengths)[:, None] * gaps
    force = np.zeros_like(positions)
    np.add.at(force, bonds[:, 0], pull)
    np.add.at(force, bonds[:, 1], -pull)
    return force


# One dashpot step of length tau for a group of bonds sharing no particle, so each bond's kick sees velocities no
# other bond in the group has touched and the group can go at once. A dashpot slows the stretching speed s as
# ds/dt = −c (1/mᵢ + 1/mⱼ) s, which over tau multiplies s by exactly exp(−c (1/mᵢ + 1/mⱼ) tau). The change is an
# equal and opposite impulse along the bond, so momentum and angular momentum stay as they were.
def dashpot_kick(positions, velocities, masses, group, c, tau):
    if len(np.unique(group)) != group.size:
        raise ValueError("a dashpot group's bonds must share no particle")
    first, second = group[:, 0], group[:, 1]
    gaps = bond_vectors(positions, group)
    directions = gaps / np.linalg.norm(gaps, axis=1)[:, None]
    speeds = np.sum((velocities[second] - velocities[first]) * directions, axis=1)
    inverse_mass_sum = 1.0 / masses[first] + 1.0 / masses[second]
    speed_change = speeds * (np.exp(-c * inverse_mass_sum * tau) - 1.0)
    impulse = (speed_change / inverse_mass_sum)[:, None] * directions
    kicked = velocities.copy()
    kicked[first] -= impulse / masses[first][:, None]
    kicked[second] += impulse / masses[second][:, None]
    return kicked


# All the dashpots solved together, for strong ones: taken in turn at c = 50, each undoes part of what the last did,
# and the slow bending ends up damped too little (docs/research/INTEGRATOR.md, scheme D).
# With s every bond's stretching speed, the dashpots give ds/dt = −c G s, where G says how fast an impulse along one
# bond changes the stretching of each. So over tau the bonds' impulses add up to (1 − exp(−c G tau)) / G times s, and
# this matrix is that factor, worked out once from the rest shape. G holds only angles between bonds, so it doesn't
# change as the body turns, and changes by about the strain as it deforms: for small pushes only.
def joint_dashpot_matrix(positions, masses, bonds, c, tau):
    directions = bond_vectors(positions, bonds) / bond_lengths(positions, bonds)[:, None]
    stretching = np.zeros((len(bonds), len(positions), 2))
    rows = np.arange(len(bonds))
    stretching[rows, bonds[:, 0]] = -directions
    stretching[rows, bonds[:, 1]] = directions
    weighted = (stretching / np.sqrt(masses)[None, :, None]).reshape(len(bonds), -1)
    rates, shapes = np.linalg.eigh(weighted @ weighted.T)
    factors = np.full(len(rates), c * tau)
    moving = rates != 0.0
    factors[moving] = -np.expm1(-c * tau * rates[moving]) / rates[moving]
    return (shapes * factors) @ shapes.T


# The impulses go equally and oppositely along the bonds where they are now, so momentum and angular momentum stay as
# they were, however good the matrix is.
def joint_dashpot_kick(positions, velocities, masses, bonds, matrix):
    directions = bond_vectors(positions, bonds) / bond_lengths(positions, bonds)[:, None]
    speeds = np.sum((velocities[bonds[:, 1]] - velocities[bonds[:, 0]]) * directions, axis=1)
    impulses = (matrix @ speeds)[:, None] * directions
    change = np.zeros_like(velocities)
    np.add.at(change, bonds[:, 0], impulses)
    np.add.at(change, bonds[:, 1], -impulses)
    return velocities + change / masses[:, None]
