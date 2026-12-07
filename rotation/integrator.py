"""Stepping a body in time: velocity Verlet for the springs, wrapped in two half dashpot steps (docs/METHOD.md,
scheme C of docs/research/INTEGRATOR.md), and the pushes from outside.

Every part of a step is a kick along a bond, a kick from outside, or a straight drift, so with no outside force the
step keeps momentum and angular momentum to rounding.
"""

import numpy as np

from rotation import forces, measure
from rotation.vectors import sideways


# Splits the bonds into groups that share no particle, so the dashpot kick can do each group at once. Each bond goes
# into the first group that has neither of its particles yet, in the bonds' listed order, so the groups are fixed by
# the bonds alone (rule 10) and work for any body, one with broken bonds too.
def dashpot_groups(bonds):
    groups = []
    used = []
    for bond in bonds.tolist():
        for members, particles in zip(groups, used):
            if bond[0] not in particles and bond[1] not in particles:
                members.append(bond)
                particles.update(bond)
                break
        else:
            groups.append([bond])
            used.append(set(bond))
    return [np.array(members, dtype=np.int64) for members in groups]


# A short push, over in an instant: Δv = J / m on one particle, between two steps.
def impulse(velocities, masses, particle, J):
    pushed = velocities.copy()
    pushed[particle] += J / masses[particle]
    return pushed


# A push shared evenly round a wheel: the same force on every rim particle, across the line to the centre, so
# anticlockwise for a positive torque (docs/SHOWING.md, "Simulation 7"). On a wheel that looks the same after a
# sixth of a turn the forces cancel, so it turns without sliding.
def rim_push(positions, masses, rim, torque):
    offsets = positions[rim] - measure.centre_of_mass(positions, masses)
    distances = np.linalg.norm(offsets, axis=1)
    push = np.zeros_like(positions)
    push[rim] = torque / np.sum(distances) * sideways(offsets) / distances[:, None]
    return push


def dashpot_half_step(positions, velocities, masses, groups, c, tau):
    for group in groups:
        velocities = forces.dashpot_kick(positions, velocities, masses, group, c, tau)
    return velocities


# Velocity Verlet for the springs and the outside forces, the dashpots left out. `spring` is the spring forces at
# `positions`, carried from the last step so each step works them out once. `outside_now` and `outside_next` are the
# outside forces at the step's start and end, so a force that changes in time is averaged over the step.
# Returns the new positions, velocities and spring forces.
def spring_step(positions, velocities, spring, masses, bonds, rest, k, dt, outside_now, outside_next):
    inverse_masses = (1.0 / masses)[:, None]
    velocities = velocities + (dt / 2) * (spring + outside_now) * inverse_masses
    positions = positions + dt * velocities
    spring = forces.spring_forces(positions, bonds, rest, k)
    velocities = velocities + (dt / 2) * (spring + outside_next) * inverse_masses
    return positions, velocities, spring


# One step of length dt. The second half dashpot step takes the groups in reverse order: that makes the step symmetric
# in time, which is what makes it second order.
def step(positions, velocities, spring, masses, bonds, rest, k, c, dt, groups, outside_now, outside_next):
    velocities = dashpot_half_step(positions, velocities, masses, groups, c, dt / 2)
    positions, velocities, spring = spring_step(
        positions, velocities, spring, masses, bonds, rest, k, dt, outside_now, outside_next)
    velocities = dashpot_half_step(positions, velocities, masses, groups[::-1], c, dt / 2)
    return positions, velocities, spring


# The same step with every dashpot solved together, for strong dashpots and small strains. `half_matrix` is
# forces.joint_dashpot_matrix for half a step, dt / 2, and holds c.
def joint_step(positions, velocities, spring, masses, bonds, rest, k, dt, half_matrix, outside_now, outside_next):
    velocities = forces.joint_dashpot_kick(positions, velocities, masses, bonds, half_matrix)
    positions, velocities, spring = spring_step(
        positions, velocities, spring, masses, bonds, rest, k, dt, outside_now, outside_next)
    velocities = forces.joint_dashpot_kick(positions, velocities, masses, bonds, half_matrix)
    return positions, velocities, spring
