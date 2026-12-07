"""Simulation 6's sideways dampers, the second invented law: they keep momentum, and lose angular momentum on purpose,
at the rate derived for a body turning as one (docs/SHOWING.md, "sideways").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_sideways.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import integrator, lattice, measure, runs  # noqa: E402

sideways = runs.load_simulation("06_sideways.py")

BODY = lattice.triangular_rod(8, 4)
J = np.array([0.0, 1e-4])
# The brief's tolerance for P and L, relative ("Checks" in project.md).
CONSERVATION_TOLERANCE = 1e-10
# A kick this short changes the speeds by c·tau, 1e-6 of themselves, so the rate is exact to about that.
TAU = 1e-6
RATE_TOLERANCE = 1e-5


class TheKick(unittest.TestCase):
    def test_a_body_turning_as_one_is_braked_at_the_derived_rate(self):
        rest, masses, bonds = BODY
        offsets = rest - measure.centre_of_mass(rest, masses)
        spinning = 0.01 * np.stack([-offsets[:, 1], offsets[:, 0]], axis=1)
        kicked = sideways.sideways_kick(rest, spinning, masses, integrator.dashpot_groups(bonds), 1.0, TAU)
        before, after = (measure.angular_momentum(rest, v, masses) for v in (spinning, kicked))
        rate = (before - after) / before / TAU
        self.assertLess(abs(rate / sideways.braking_rate(BODY, 1.0) - 1.0), RATE_TOLERANCE)

    # Every bond is 1 long, so each brakes as much: the number of bonds over I.
    def test_the_derived_rate_is_the_bonds_over_I(self):
        rest, masses, bonds = BODY
        by_hand = 0.3 * len(bonds) / measure.moment_of_inertia(rest, masses)
        self.assertLess(abs(sideways.braking_rate(BODY, 0.3) / by_hand - 1.0), CONSERVATION_TOLERANCE)

    def test_stretching_along_a_bond_is_left_alone(self):
        positions, masses, bonds = lattice.dumbbell(1.0)
        apart = np.array([[-0.1, 0.0], [0.2, 0.0]])
        self.assertTrue(np.array_equal(sideways.sideways_kick(positions, apart, masses, [bonds], 1.0, 0.5), apart))


class TheRun(unittest.TestCase):
    def pushed(self, strength):
        return sideways.run_sideways(BODY, J, strength, until=60.0, every=1.0)

    def test_momentum_is_kept_and_angular_momentum_is_lost_on_purpose(self):
        run = self.pushed(0.5)
        for velocities in run["velocities"]:
            self.assertLess(np.max(np.abs(measure.momentum(velocities, BODY[1]) - J)) / J[1], CONSERVATION_TOLERANCE)
        self.assertLess(abs(run["L"][-1] / run["L"][0]), 0.01)

    # Nothing else in the run touches L, and the rod is simulation 2's.
    def test_with_no_sideways_dampers_it_is_the_real_rod(self):
        rest, masses, bonds = BODY
        start = integrator.impulse(np.zeros_like(rest), masses, 0, J)
        real = runs.run_frames(rest, start, masses, bonds, 1.0, sideways.rod.C_WAVE, sideways.rod.DT, 60.0, 1.0, "test")
        run = self.pushed(0.0)
        for name in ("times", "frames", "velocities", "strains", "L"):
            self.assertTrue(np.array_equal(run[name], real[name]), name)
        self.assertLess(np.max(np.abs(run["L"] / run["L"][0] - 1.0)), CONSERVATION_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
