"""The bodies every simulation starts from: the dumbbell, the triangular rod, the wheel and the straight row.

Each builder returns positions (N, 2), masses (N,) and bonds (B, 2), the bonds as index pairs, lower index first.
Units are the dimensionless ones of docs/THEORY.md: mass 1, spacing 1.
"""

import numpy as np

# Rows of the triangular lattice sit √3/2 apart, so every neighbour, beside or above, is one spacing away.
ROW_HEIGHT = np.sqrt(3.0) / 2.0

# A particle inside a triangular lattice has this many neighbours; one on its edge has fewer.
NEIGHBOURS_INSIDE = 6


def dumbbell(length):
    positions = np.array([[0.0, 0.0], [length, 0.0]], dtype=np.float64)
    masses = np.ones(2, dtype=np.float64)
    bonds = np.array([[0, 1]], dtype=np.int64)
    return positions, masses, bonds


# One straight row along x, each particle tied to the next: simulation 7's train. Nothing holds it straight, so it is
# for pushes along the row only.
def straight_row(n_particles):
    positions = np.zeros((n_particles, 2), dtype=np.float64)
    positions[:, 0] = np.arange(n_particles)
    masses = np.ones(n_particles, dtype=np.float64)
    bonds = np.array([[p, p + 1] for p in range(n_particles - 1)], dtype=np.int64)
    return positions, masses, bonds


# Particle p sits at row p // n_along and column p % n_along; odd rows are shifted half a spacing to the right.
def triangular_rod(n_along, n_across):
    positions = np.zeros((n_along * n_across, 2), dtype=np.float64)
    for row in range(n_across):
        for column in range(n_along):
            particle = row * n_along + column
            positions[particle, 0] = column + 0.5 * (row % 2)
            positions[particle, 1] = row * ROW_HEIGHT
    masses = np.ones(n_along * n_across, dtype=np.float64)
    bonds = np.array(triangular_rod_bonds(n_along, n_across), dtype=np.int64)
    return positions, masses, bonds


# The particles of a rod's last n_columns columns, in index order: the far end's patch, whose own slide and turn
# sets the spin-up time (docs/METHOD.md).
def last_columns(n_along, n_across, n_columns):
    return np.array([row * n_along + column for row in range(n_across)
                     for column in range(n_along - n_columns, n_along)], dtype=np.int64)


# Bonds are built by construction, not by a distance search, so their order is fixed (rule 10): for each particle in
# turn, its right-hand neighbour, then its upper-left and upper-right ones. Every bond's lower index is the particle
# it was listed from.
def triangular_rod_bonds(n_along, n_across):
    bonds = []
    for row in range(n_across):
        for column in range(n_along):
            particle = row * n_along + column
            if column + 1 < n_along:
                bonds.append((particle, particle + 1))
            if row + 1 < n_across:
                bonds.extend((particle, above) for above in neighbours_above(row, column, n_along))
    return bonds


# The row above sits half a spacing right of an even row and half left of an odd one, so the two particles above
# are columns (c - 1, c) from an even row and (c, c + 1) from an odd one. At the ends only one of them exists.
def neighbours_above(row, column, n_along):
    first_column = column - 1 + row % 2
    above_row_start = (row + 1) * n_along
    return [above_row_start + c for c in (first_column, first_column + 1) if 0 <= c < n_along]


# Every lattice point within `radius` of one particle, which sits at the origin. The point (column, row) is at
# x = column + row / 2, so its squared distance is column² + column·row + row², a whole number: rounding never decides
# which points are in. Particles are listed row by row from the bottom, left to right, and the bonds as the rod's are.
def triangular_wheel(radius):
    reach = int(np.ceil(radius / ROW_HEIGHT))
    points = [(column, row) for row in range(-reach, reach + 1) for column in range(-2 * reach, 2 * reach + 1)
              if column ** 2 + column * row + row ** 2 <= radius ** 2]
    particle_at = {point: particle for particle, point in enumerate(points)}
    positions = np.array([[column + 0.5 * row, row * ROW_HEIGHT] for column, row in points], dtype=np.float64)
    bonds = []
    for particle, (column, row) in enumerate(points):
        neighbours = [(column + 1, row), (column - 1, row + 1), (column, row + 1)]
        bonds.extend((particle, particle_at[point]) for point in neighbours if point in particle_at)
    return positions, np.ones(len(points), dtype=np.float64), np.array(bonds, dtype=np.int64)


# The particles on a lattice body's edge, in index order: those missing a neighbour.
def edge_particles(n_particles, bonds):
    return np.flatnonzero(np.bincount(bonds.ravel(), minlength=n_particles) < NEIGHBOURS_INSIDE)
