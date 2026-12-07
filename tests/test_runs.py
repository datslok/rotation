"""Tests of rotation/runs.py: a body stepped after a push, its positions and strains kept for drawing.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_runs.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, runs  # noqa: E402
from rotation.vectors import cross  # noqa: E402

K = 1.0
C = 0.5
DT = 0.05
J = np.array([0.0, 0.01])


class TheRunAfterAPush(unittest.TestCase):
    def setUp(self):
        self.positions, self.masses, self.bonds = lattice.triangular_rod(6, 3)
        self.velocities = integrator.impulse(np.zeros_like(self.positions), self.masses, 0, J)
        self.run = runs.run_frames(self.positions, self.velocities, self.masses, self.bonds, K, C, DT, until=2.0,
                                   every=0.5, progress_label="test")

    def test_it_keeps_a_frame_at_the_start_and_one_every_interval(self):
        self.assertEqual(self.run["times"].tolist(), [0.0, 0.5, 1.0, 1.5, 2.0])
        self.assertTrue(np.array_equal(self.run["frames"][0], self.positions))

    def test_each_frames_strain_is_its_bonds_strain(self):
        rest = forces.rest_lengths(self.positions, self.bonds)
        for frame, strain in zip(self.run["frames"], self.run["strains"]):
            self.assertTrue(np.array_equal(strain, forces.bond_strain(frame, self.bonds, rest)))

    def test_L_is_the_pushes_and_kept_in_every_frame(self):
        centre = measure.centre_of_mass(self.positions, self.masses)
        J_d = cross(self.positions[0] - centre, J)
        self.assertLess(np.max(np.abs(self.run["L"] - J_d)) / abs(J_d), 1e-10)

    def test_each_frames_velocities_give_its_L(self):
        self.assertTrue(np.array_equal(self.run["velocities"][0], self.velocities))
        for positions, velocities, L in zip(self.run["frames"], self.run["velocities"], self.run["L"]):
            self.assertEqual(measure.angular_momentum(positions, velocities, self.masses), L)

    def test_it_matches_stepping_by_hand_exactly(self):
        positions, velocities = self.positions, self.velocities
        rest = forces.rest_lengths(positions, self.bonds)
        groups = integrator.dashpot_groups(self.bonds)
        spring = forces.spring_forces(positions, self.bonds, rest, K)
        no_force = np.zeros_like(positions)
        for _ in range(40):
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, self.masses, self.bonds, rest, K, C, DT, groups, no_force, no_force)
        self.assertTrue(np.array_equal(self.run["frames"][-1], positions))


if __name__ == "__main__":
    unittest.main()
