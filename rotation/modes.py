"""A body's ways of wobbling: the small motions about its rest shape, each at its own frequency.

The slowest one sets how long "settled" waits (docs/THEORY.md) and the bending time simulation 2 predicts
(docs/research/LATTICE.md). Damping is left out: these are the undamped frequencies.
"""

import numpy as np

# A 2D body moves freely in 3 ways, two slides and a turn, at frequency 0; they are not wobbles.
RIGID_MOTIONS = 3


# How the springs push back on a small motion, as one 2N × 2N matrix. A bond along the unit vector e adds k e eᵀ to
# its two particles' own blocks and −k e eᵀ to the blocks between them: only stretch along the bond costs energy.
def stiffness_matrix(positions, bonds, k):
    n_particles = len(positions)
    stiffness = np.zeros((2 * n_particles, 2 * n_particles))
    for i, j in bonds.tolist():
        direction = positions[j] - positions[i]
        direction /= np.linalg.norm(direction)
        block = k * np.outer(direction, direction)
        stiffness[2 * i:2 * i + 2, 2 * i:2 * i + 2] += block
        stiffness[2 * j:2 * j + 2, 2 * j:2 * j + 2] += block
        stiffness[2 * i:2 * i + 2, 2 * j:2 * j + 2] -= block
        stiffness[2 * j:2 * j + 2, 2 * i:2 * i + 2] -= block
    return stiffness


# The squared frequencies are the eigenvalues of M^(−1/2) K M^(−1/2); the 3 smallest are the rigid motions at 0.
def slowest_wobble_period(positions, masses, bonds, k):
    scale = 1.0 / np.sqrt(np.repeat(masses, 2))
    squared_frequencies = np.linalg.eigvalsh(scale[:, None] * stiffness_matrix(positions, bonds, k) * scale[None, :])
    return 2.0 * np.pi / np.sqrt(squared_frequencies[RIGID_MOTIONS])
