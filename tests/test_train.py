"""Simulation 7's train, on a short one: its centre moves as Newton says whatever goes on inside, the far end waits for
the news, and the squeeze keeps to the causal bound (docs/research/MINIMUM_STRAIN.md, "Route A made sharp").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_train.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import lattice, runs  # noqa: E402

train = runs.load_simulation("07_train.py")

N = 10
ROUNDING_TOLERANCE = 1e-12
# Adding up a push in 10 000 steps: the trapezoid rule's error is about (step / crossing)² = 1e-8.
SUM_TOLERANCE = 1e-6
# The centre's distance: Verlet adds up a changing push to about (dt / crossing)² = (0.05 / 9)² = 3e-5.
CENTRE_TOLERANCE = 1e-4
# Positions near 10 round at about 2e-15, against squeezes of about 1e-7.
SQUEEZE_ROUNDING = 1e-6


class TheRow(unittest.TestCase):
    def test_a_straight_row_one_apart(self):
        positions, masses, bonds = lattice.straight_row(4)
        self.assertEqual(positions.tolist(), [[0.0, 0.0], [1.0, 0.0], [2.0, 0.0], [3.0, 0.0]])
        self.assertEqual(masses.tolist(), [1.0] * 4)
        self.assertEqual(bonds.tolist(), [[0, 1], [1, 2], [2, 3]])


class ThePushes(unittest.TestCase):
    def test_how_far_a_rigid_train_gets_is_the_push_added_up_twice(self):
        times = np.linspace(0.0, 1.0, 10001)
        for name, (strength, moved) in train.PUSHES.items():
            a = np.array([strength(t) for t in times])
            v = np.concatenate([[0.0], np.cumsum((a[1:] + a[:-1]) / 2.0 * np.diff(times))])
            x = np.sum((v[1:] + v[:-1]) / 2.0 * np.diff(times))
            self.assertLess(abs(moved / x - 1.0), SUM_TOLERANCE, name)

    # A smooth row is squeezed most at the pushed end, by a ℓ / v² at the push's strongest. The least is 2X / ℓ, with X
    # 1/2, 1/3 and 1/6 of a ℓ² / v² for these three.
    def test_the_smooth_rows_squeeze_by_hand(self):
        for name, over_least in (("sudden", 1.0), ("fading", 1.5), ("growing", 3.0)):
            self.assertLess(abs(train.smooth_over_least(name) - over_least), 1e-3, name)


class TheTrain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measured = {(name, 0.0): train.first_crossing(N, name, 0.0) for name in train.PUSHES}
        for c in (0.5, 50.0):
            cls.measured["sudden", c] = train.first_crossing(N, "sudden", c, train.DT_LEAKY)

    def test_its_centre_moves_as_newton_says_whatever_goes_on_inside(self):
        for case, result in self.measured.items():
            self.assertLess(abs(result["centre"] / result["X"] - 1.0), CENTRE_TOLERANCE, case)

    # Geometry, with no physics in it: the mean of the row's motion is at most the far end's plus half of ε ℓ. So this
    # holds however the push travels.
    def test_the_least_squeeze_holds_once_the_far_ends_own_motion_is_taken_off(self):
        for case, result in self.measured.items():
            least = 1.0 - result["far_share"]
            self.assertGreater(result["largest"], least * (1.0 - SQUEEZE_ROUNDING) * (1.0 - CENTRE_TOLERANCE), case)

    # By design: without dashpots the news keeps to the speed of sound, all but a faint tail.
    def test_without_dashpots_the_far_end_waits_and_nothing_gets_below_the_least(self):
        for name in train.PUSHES:
            result = self.measured[name, 0.0]
            self.assertLess(result["far_share"], 0.1, name)
            self.assertGreater(result["largest"], 1.0, name)

    def test_strong_dashpots_carry_the_news_ahead_and_the_squeeze_drops_below_the_least(self):
        result = self.measured["sudden", 50.0]
        self.assertGreater(result["far_share"], 0.5)
        self.assertLess(result["largest"], 0.5)

    # A slowly changing push leaves no ringing, so the row is squeezed as a smooth one is.
    def test_a_growing_push_squeezes_it_as_a_smooth_row(self):
        self.assertLess(abs(self.measured["growing", 0.0]["largest"] / train.smooth_over_least("growing") - 1.0), 0.02)

    # Strong dashpots spoil the splitting step's accuracy (docs/research/INTEGRATOR.md), so they get shorter steps.
    def test_half_the_time_step_gives_the_same_squeeze(self):
        for c, dt in ((0.0, train.DT), (50.0, train.DT_LEAKY)):
            finer = train.first_crossing(N, "sudden", c, dt / 2.0)
            self.assertLess(abs(finer["largest"] / self.measured["sudden", c]["largest"] - 1.0), 2e-3, c)


if __name__ == "__main__":
    unittest.main()
