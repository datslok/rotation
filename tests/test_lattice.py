"""Tests of rotation/lattice.py, the bodies every simulation starts from: the dumbbell and the triangular rod.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_lattice.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import lattice  # noqa: E402

# The spacing is 1 (docs/THEORY.md, "Dimensionless units"); bond lengths come from sums of halves and √3/2, so they
# are 1 to rounding.
LENGTH_TOLERANCE = 1e-12

# The rod of simulation 2, the one LATTICE.md counted: 240 particles, 629 springs, 3 zero modes.
N_ALONG = 40
N_ACROSS = 6


# The rigidity matrix turns small particle motions into bond stretches (docs/research/LATTICE.md). Its null space
# holds the motions that stretch no bond: 3 for a rigid body in 2D (two slides, one turn), more if it has floppy modes.
def zero_mode_count(positions, bonds):
    n_particles = len(positions)
    rigidity = np.zeros((len(bonds), 2 * n_particles))
    for row, (i, j) in enumerate(bonds):
        direction = positions[j] - positions[i]
        direction /= np.linalg.norm(direction)
        rigidity[row, 2 * i:2 * i + 2] = -direction
        rigidity[row, 2 * j:2 * j + 2] = direction
    return 2 * n_particles - np.linalg.matrix_rank(rigidity)


def bond_lengths(positions, bonds):
    return np.linalg.norm(positions[bonds[:, 1]] - positions[bonds[:, 0]], axis=1)


class TheDumbbell(unittest.TestCase):
    def test_two_unit_masses_joined_by_one_bond_of_the_given_length(self):
        positions, masses, bonds = lattice.dumbbell(3.0)
        self.assertEqual(positions.shape, (2, 2))
        self.assertEqual(masses.tolist(), [1.0, 1.0])
        self.assertEqual(bonds.tolist(), [[0, 1]])
        self.assertLess(abs(bond_lengths(positions, bonds)[0] - 3.0), LENGTH_TOLERANCE)

    def test_arrays_are_fixed_size_float64_and_integer_bonds(self):
        positions, masses, bonds = lattice.dumbbell(1.0)
        self.assertEqual(positions.dtype, np.float64)
        self.assertEqual(masses.dtype, np.float64)
        self.assertEqual(bonds.dtype, np.int64)


class TheTriangularRod(unittest.TestCase):
    def setUp(self):
        self.positions, self.masses, self.bonds = lattice.triangular_rod(N_ALONG, N_ACROSS)

    def test_the_40_by_6_rod_has_240_unit_masses_and_629_bonds(self):
        self.assertEqual(self.positions.shape, (240, 2))
        self.assertEqual(self.masses.tolist(), [1.0] * 240)
        self.assertEqual(self.bonds.shape, (629, 2))

    def test_arrays_are_fixed_size_float64_and_integer_bonds(self):
        self.assertEqual(self.positions.dtype, np.float64)
        self.assertEqual(self.masses.dtype, np.float64)
        self.assertEqual(self.bonds.dtype, np.int64)

    def test_every_bond_has_length_one(self):
        largest_error = np.max(np.abs(bond_lengths(self.positions, self.bonds) - 1.0))
        self.assertLess(largest_error, LENGTH_TOLERANCE)

    # Each bond is listed once, lower index first, in order of its lower index, so the order is fixed (rule 10).
    def test_bonds_are_listed_once_lower_index_first_in_order(self):
        pairs = [tuple(bond) for bond in self.bonds.tolist()]
        self.assertEqual(len(set(pairs)), len(pairs))
        self.assertTrue(all(i < j for i, j in pairs))
        self.assertEqual([i for i, _ in pairs], sorted(i for i, _ in pairs))

    def test_particle_index_is_row_times_length_plus_column(self):
        row, column = 3, 7
        particle = row * N_ALONG + column
        expected_x = column + 0.5 * (row % 2)
        expected_y = row * np.sqrt(3.0) / 2.0
        self.assertLess(abs(self.positions[particle, 0] - expected_x), LENGTH_TOLERANCE)
        self.assertLess(abs(self.positions[particle, 1] - expected_y), LENGTH_TOLERANCE)

    def test_particles_away_from_the_edges_have_six_neighbours(self):
        neighbour_count = np.bincount(self.bonds.ravel(), minlength=len(self.positions))
        for row in range(1, N_ACROSS - 1):
            for column in range(1, N_ALONG - 1):
                self.assertEqual(neighbour_count[row * N_ALONG + column], 6, (row, column))

    # An independent count: every pair of particles one spacing apart, found by brute force, must be a bond.
    def test_the_bonds_are_exactly_the_pairs_one_spacing_apart(self):
        gaps = self.positions[:, None, :] - self.positions[None, :, :]
        distances = np.linalg.norm(gaps, axis=2)
        first, second = np.nonzero(np.abs(distances - 1.0) < 1e-6)
        nearest_pairs = {(i, j) for i, j in zip(first.tolist(), second.tolist()) if i < j}
        self.assertEqual({tuple(bond) for bond in self.bonds.tolist()}, nearest_pairs)

    # The rod moves freely only as a rigid body: two slides and a turn (LATTICE.md, Laman's theorem).
    def test_the_rod_has_exactly_the_three_rigid_zero_modes(self):
        self.assertEqual(zero_mode_count(self.positions, self.bonds), 3)


if __name__ == "__main__":
    unittest.main()
