"""Simulation 6's invented law (sims/06_wrong_force.py): the push shared evenly over the body at once, so it slides as
a block and never turns. Its test asserts that it breaks angular momentum, on purpose (the brief's "Checks"), and
keeps momentum, as the user chose (docs/SHOWING.md, "three universes").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_wrong_force.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import lattice, measure, predict, runs  # noqa: E402

wrong_force_sim = runs.load_simulation("06_wrong_force.py")

ROUNDING_TOLERANCE = 1e-12


class TheSharedPush(unittest.TestCase):
    def setUp(self):
        self.positions, self.masses, _ = lattice.triangular_rod(8, 3)
        self.J = np.array([0.0, 0.1])
        self.velocities = wrong_force_sim.share_the_push(np.zeros_like(self.positions), self.masses, self.J)

    def test_it_keeps_momentum(self):
        P = measure.momentum(self.velocities, self.masses)
        self.assertLess(np.max(np.abs(P - self.J)), ROUNDING_TOLERANCE)

    def test_it_breaks_angular_momentum_on_purpose(self):
        # A push on corner 0 puts in L = J·d under real laws; the shared push leaves the body with none.
        centre = measure.centre_of_mass(self.positions, self.masses)
        J_d = predict.omega_from_impulse(self.positions[0] - centre, self.J, 1.0)
        L = measure.angular_momentum(self.positions, self.velocities, self.masses)
        self.assertLess(abs(L), ROUNDING_TOLERANCE)
        self.assertGreater(abs(L - J_d), 0.1 * abs(J_d))

    def test_every_particle_moves_together(self):
        self.assertTrue(np.all(self.velocities == self.velocities[0]))


if __name__ == "__main__":
    unittest.main()
