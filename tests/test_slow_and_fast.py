"""Simulation 5, slow and fast forces, on a small rod: both pushes deliver all of J, L follows the torque, the far end
follows the modes, and the error of τ = Iα falls as the push gets slower (docs/SHOWING.md, "Simulation 5").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_slow_and_fast.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import lattice, measure, modes, runs  # noqa: E402
from rotation.vectors import cross  # noqa: E402

slow = runs.load_simulation("05_slow_and_fast.py")

BODY = lattice.triangular_rod(8, 4)
FAR = lattice.last_columns(8, 4, 2)
BEND = modes.slowest_wobble_period(*BODY, 1.0)
J = 1e-4
# As in test_stiffness.py: damps the small rod about as c = 50 does the 40 × 6 one.
C = 5.0
SHAPES = ("smooth", "switched")
# The brief's tolerance for P and L, relative ("Checks" in project.md).
CONSERVATION_TOLERANCE = 1e-10
ROUNDING_TOLERANCE = 1e-12
# How far the far end may be from its prediction, as a share of the final spin: 3 % of the smallest error the simulation
# measures, 0.37 %.
MODES_TOLERANCE = 1e-4
# 10 times slower: the laws 1 / t² and 1 / t hold in the slow limit, so from 5 bends to 50 they are near, not exact.
RATIO_TOLERANCE = 0.1


class ThePushes(unittest.TestCase):
    # A step's kick is the mean of the force at its two ends, so this is what a run adds up.
    def test_both_deliver_all_of_J(self):
        dt = slow.rod.DT
        for shape in SHAPES:
            force = [slow.SHAPES[shape](n * dt, 100 * dt) for n in range(201)]
            total = sum(dt * (now + after) / 2.0 for now, after in zip(force, force[1:]))
            self.assertLess(abs(total - 1.0), ROUNDING_TOLERANCE, shape)

    def test_the_modes_get_the_same_push(self):
        for shape in SHAPES:
            for t in (0.7, 3.1, 8.0):
                from_terms = sum(size * np.exp(rate * t) for size, rate in slow.TERMS[shape](10.0))
                self.assertLess(abs(from_terms - slow.SHAPES[shape](t, 10.0)), ROUNDING_TOLERANCE, (shape, t))

    def test_the_smooth_one_starts_and_ends_at_nothing(self):
        self.assertEqual(slow.SHAPES["smooth"](0.0, 10.0), 0.0)
        self.assertLess(slow.SHAPES["smooth"](10.0, 10.0), ROUNDING_TOLERANCE)
        self.assertEqual(slow.SHAPES["smooth"](10.1, 10.0), 0.0)


class DuringThePush(unittest.TestCase):
    # Hard enough that the rod turns while it is pushed, so the lever arm changes; weak dashpots, taken in turn.
    def test_L_follows_the_torque_and_P_the_force(self):
        rest, masses, bonds = BODY
        dt = slow.rod.DT
        for shape in SHAPES:
            for joint in (False, True):
                force = slow.corner_force(BODY, 0.5, shape, 10.0)
                run = runs.run_frames(rest, np.zeros_like(rest), masses, bonds, 1.0, C, dt, 15.0, dt, "test",
                                      joint_dashpots=joint, outside_force=force)
                outside = np.array([force(t)[0] for t in run["times"]])
                centres = np.array([measure.centre_of_mass(positions, masses) for positions in run["frames"]])
                torque = cross(run["frames"][:, 0] - centres, outside)
                added = np.concatenate([[0.0], np.cumsum(dt * (torque[1:] + torque[:-1]) / 2.0)])
                self.assertLess(np.max(np.abs(run["L"] - added)) / abs(added[-1]), CONSERVATION_TOLERANCE)
                P = measure.momentum(run["velocities"][-1], masses)
                self.assertLess(np.max(np.abs(P - [0.0, 0.5])), CONSERVATION_TOLERANCE)

    def test_the_far_end_follows_the_modes(self):
        for shape in SHAPES:
            run = slow.push(BODY, J, FAR, shape, BEND, C, BEND)
            predicted = slow.gap_from_modes(BODY, FAR, shape, run["duration"], C, run["times"])
            gap = run["omega_far"] - run["omega_newton"]
            self.assertGreater(np.max(np.abs(predicted)), 0.1)
            self.assertLess(np.max(np.abs(gap - predicted)), MODES_TOLERANCE, shape)


class TheError(unittest.TestCase):
    def test_ten_times_slower_is_100_times_better_smooth_and_10_times_switched(self):
        for shape, better in (("smooth", 100.0), ("switched", 10.0)):
            fast, slower = (slow.largest_gap(slow.push(BODY, J, FAR, shape, bends * BEND, C, BEND))
                            for bends in (5.0, 50.0))
            self.assertLess(abs(fast / slower / better - 1.0), RATIO_TOLERANCE, (shape, fast, slower))


if __name__ == "__main__":
    unittest.main()
