"""Simulation 6's second animation (sims/06_stiffer_to_newton.py): the same push on a stiffer body bends it less and
sooner, and puts in the same angular momentum (docs/LIMIT.md).

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_stiffer.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import lattice, measure, runs  # noqa: E402
from rotation.vectors import cross  # noqa: E402

stiffer_sim = runs.load_simulation("06_stiffer_to_newton.py")

# The brief's tolerance for L.
L_TOLERANCE = 1e-10
# The scaling is exact for a linear body. The first nonlinear terms are smaller by about the strain, and the push
# leaves the corner at 1e-6 of the sound speed; a thousand times that is ample room.
J = np.array([0.0, 1e-6])
LINEAR_TOLERANCE = 1e-3
STIFFER = 100.0


class TheSamePushOnAStifferBody(unittest.TestCase):
    def setUp(self):
        self.body = lattice.triangular_rod(6, 3)
        self.soft = stiffer_sim.run_springs(self.body, J, 1.0, until=20.0, every=2.0)
        self.stiff = stiffer_sim.run_springs(self.body, J, STIFFER, until=2.0, every=0.2)

    # x(k, t) = J / √(km) · f(√(k/m) t): 100 times stiffer bends a tenth as much, ten times sooner.
    def test_it_bends_a_tenth_as_much_ten_times_sooner(self):
        rest, masses, _ = self.body
        for soft, stiff in zip(self.soft["frames"][1:], self.stiff["frames"][1:]):
            soft_bend = measure.deformation(rest, soft, masses)
            stiff_bend = measure.deformation(rest, stiff, masses)
            mismatch = np.max(np.abs(10.0 * stiff_bend - soft_bend))
            self.assertLess(mismatch / np.max(np.abs(soft_bend)), LINEAR_TOLERANCE)

    def test_L_is_the_same_at_every_stiffness(self):
        rest, masses, _ = self.body
        J_d = cross(rest[0] - measure.centre_of_mass(rest, masses), J)
        for run in (self.soft, self.stiff):
            self.assertLess(np.max(np.abs(run["L"] - J_d)) / abs(J_d), L_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
