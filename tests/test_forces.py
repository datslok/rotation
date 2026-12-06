"""Tests of rotation/forces.py: springs and dashpots along bonds, and rotation/vectors.py's cross product.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_forces.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, lattice  # noqa: E402
from rotation.vectors import cross, rotate  # noqa: E402
from rotation.measure import angular_momentum, momentum  # noqa: E402

# Sums of a few hundred terms of size about 1 cancel to rounding, a few times 1e-16 each; 1e-12 leaves room.
ROUNDING_TOLERANCE = 1e-12

# A fixed seed (rule 10) for the jiggled rod: every bond stretched or squeezed differently, velocities everywhere.
SEED = 20261206
JIGGLE = 0.05


def jiggled_rod():
    positions, masses, bonds = lattice.triangular_rod(8, 4)
    rest = forces.rest_lengths(positions, bonds)
    generator = np.random.default_rng(SEED)
    moved = positions + JIGGLE * generator.standard_normal(positions.shape)
    velocities = generator.standard_normal(positions.shape)
    return moved, velocities, masses, bonds, rest


# Bonds sharing no particle, as dashpot_kick requires: every other bond along the bottom row.
def bottom_row_group(n_along):
    return np.array([[column, column + 1] for column in range(0, n_along - 1, 2)], dtype=np.int64)


def stretching_speeds(positions, velocities, bonds):
    gaps = positions[bonds[:, 1]] - positions[bonds[:, 0]]
    directions = gaps / np.linalg.norm(gaps, axis=1)[:, None]
    relative = velocities[bonds[:, 1]] - velocities[bonds[:, 0]]
    return np.sum(relative * directions, axis=1)


class TheCrossProduct(unittest.TestCase):
    def test_x_cross_y_is_one_and_y_cross_x_minus_one(self):
        self.assertEqual(cross(np.array([1.0, 0.0]), np.array([0.0, 1.0])), 1.0)
        self.assertEqual(cross(np.array([0.0, 1.0]), np.array([1.0, 0.0])), -1.0)

    def test_it_works_row_by_row_on_arrays(self):
        a = np.array([[1.0, 2.0], [3.0, 4.0]])
        b = np.array([[5.0, 6.0], [7.0, 8.0]])
        self.assertEqual(cross(a, b).tolist(), [1.0 * 6.0 - 2.0 * 5.0, 3.0 * 8.0 - 4.0 * 7.0])


class TheRotation(unittest.TestCase):
    def test_a_quarter_turn_takes_x_to_y_and_y_to_minus_x(self):
        turned = rotate(np.array([[1.0, 0.0], [0.0, 1.0]]), np.pi / 2.0)
        self.assertLess(np.max(np.abs(turned - np.array([[0.0, 1.0], [-1.0, 0.0]]))), 1e-15)

    def test_it_keeps_lengths_and_turns_by_the_angle(self):
        v = np.array([[3.0, 4.0]])
        turned = rotate(v, 0.4)
        self.assertLess(abs(np.linalg.norm(turned) - 5.0), 1e-14)
        self.assertLess(abs(np.arctan2(turned[0, 1], turned[0, 0]) - np.arctan2(4.0, 3.0) - 0.4), 1e-14)


class TheStrain(unittest.TestCase):
    def test_rest_lengths_are_the_starting_lengths(self):
        positions, _, bonds = lattice.dumbbell(2.5)
        self.assertEqual(forces.rest_lengths(positions, bonds).tolist(), [2.5])

    def test_strain_is_the_stretch_as_a_fraction_of_the_rest_length(self):
        positions, _, bonds = lattice.dumbbell(2.0)
        rest = forces.rest_lengths(positions, bonds)
        positions[1, 0] = 2.5
        self.assertLess(abs(forces.bond_strain(positions, bonds, rest)[0] - 0.25), ROUNDING_TOLERANCE)


class TheSprings(unittest.TestCase):
    def test_the_starting_shape_feels_no_force(self):
        positions, _, bonds = lattice.triangular_rod(8, 4)
        rest = forces.rest_lengths(positions, bonds)
        largest = np.max(np.abs(forces.spring_forces(positions, bonds, rest, 1.0)))
        self.assertLess(largest, ROUNDING_TOLERANCE)

    # Stretched by 0.5 along x with k = 3: a pull of 1.5 pointing from each end towards the other.
    def test_a_stretched_dumbbell_pulls_its_ends_together_by_k_times_the_stretch(self):
        positions, _, bonds = lattice.dumbbell(2.0)
        rest = forces.rest_lengths(positions, bonds)
        positions[1, 0] = 2.5
        force = forces.spring_forces(positions, bonds, rest, 3.0)
        self.assertLess(np.max(np.abs(force - np.array([[1.5, 0.0], [-1.5, 0.0]]))), ROUNDING_TOLERANCE)

    def test_a_squeezed_dumbbell_pushes_its_ends_apart(self):
        positions, _, bonds = lattice.dumbbell(2.0)
        rest = forces.rest_lengths(positions, bonds)
        positions[1, 0] = 1.5
        force = forces.spring_forces(positions, bonds, rest, 1.0)
        self.assertLess(np.max(np.abs(force - np.array([[-0.5, 0.0], [0.5, 0.0]]))), ROUNDING_TOLERANCE)

    # Equal and opposite along the line between the two ends: no net force and no net torque, about any point.
    def test_the_forces_add_to_no_force_and_no_torque(self):
        positions, _, _, bonds, rest = jiggled_rod()
        force = forces.spring_forces(positions, bonds, rest, 1.0)
        scale = np.sum(np.abs(force))
        self.assertLess(np.max(np.abs(np.sum(force, axis=0))) / scale, ROUNDING_TOLERANCE)
        for point in (np.zeros(2), np.array([100.0, -40.0])):
            torque = np.sum(cross(positions - point, force))
            self.assertLess(abs(torque) / scale, ROUNDING_TOLERANCE * (1.0 + np.max(np.abs(point))))


class TheDashpots(unittest.TestCase):
    def test_a_kick_keeps_momentum_and_angular_momentum(self):
        positions, velocities, masses, _, _ = jiggled_rod()
        group = bottom_row_group(8)
        kicked = forces.dashpot_kick(positions, velocities, masses, group, 50.0, 0.1)
        self.assertFalse(np.array_equal(kicked, velocities))
        momentum_change = momentum(kicked, masses) - momentum(velocities, masses)
        self.assertLess(np.max(np.abs(momentum_change)), ROUNDING_TOLERANCE)
        L_before = angular_momentum(positions, velocities, masses)
        L_after = angular_momentum(positions, kicked, masses)
        self.assertLess(abs(L_after - L_before), ROUNDING_TOLERANCE)

    # The stretching speed s obeys ds/dt = −c (1/mᵢ + 1/mⱼ) s, so over τ it falls by exactly exp(−c (1/mᵢ + 1/mⱼ) τ).
    def test_a_kick_slows_the_stretching_by_the_exact_factor(self):
        positions, velocities, masses, _, _ = jiggled_rod()
        masses = masses.copy()
        masses[0] = 3.0
        group = bottom_row_group(8)
        c, tau = 0.7, 0.2
        before = stretching_speeds(positions, velocities, group)
        after = stretching_speeds(positions, forces.dashpot_kick(positions, velocities, masses, group, c, tau), group)
        expected = before * np.exp(-c * (1.0 / masses[group[:, 0]] + 1.0 / masses[group[:, 1]]) * tau)
        self.assertLess(np.max(np.abs(after - expected)), ROUNDING_TOLERANCE)

    # Sideways motion stretches no bond, so the dashpot leaves it alone.
    def test_a_kick_leaves_motion_across_the_bond_alone(self):
        positions, masses, bonds = lattice.dumbbell(2.0)
        velocities = np.array([[0.0, -1.0], [0.0, 1.0]])
        kicked = forces.dashpot_kick(positions, velocities, masses, bonds, 50.0, 0.1)
        self.assertLess(np.max(np.abs(kicked - velocities)), ROUNDING_TOLERANCE)

    # A rigid turn stretches no bond, so the dashpots leave it exactly as it was.
    def test_a_rigidly_spinning_rod_feels_no_damping(self):
        positions, masses, _ = lattice.triangular_rod(8, 4)
        omega = 0.3
        centre = np.mean(positions, axis=0)
        offsets = positions - centre
        velocities = omega * np.column_stack((-offsets[:, 1], offsets[:, 0]))
        kicked = forces.dashpot_kick(positions, velocities, masses, bottom_row_group(8), 50.0, 0.1)
        self.assertLess(np.max(np.abs(kicked - velocities)), ROUNDING_TOLERANCE)

    def test_a_group_whose_bonds_share_a_particle_is_refused(self):
        positions, velocities, masses, _, _ = jiggled_rod()
        sharing = np.array([[0, 1], [1, 2]], dtype=np.int64)
        with self.assertRaises(ValueError):
            forces.dashpot_kick(positions, velocities, masses, sharing, 1.0, 0.1)

    def test_the_kick_returns_new_velocities_and_changes_nothing_given(self):
        positions, velocities, masses, _, _ = jiggled_rod()
        velocities_copy = velocities.copy()
        forces.dashpot_kick(positions, velocities, masses, bottom_row_group(8), 1.0, 0.1)
        self.assertTrue(np.array_equal(velocities, velocities_copy))


if __name__ == "__main__":
    unittest.main()
