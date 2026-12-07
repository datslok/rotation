"""Simulation 7's breaking wheel, on a small one: springs snap only when stretched too far, and for good; L is what the
push gave while the wheel tears; the first snap comes where the slow solution puts it (docs/THEORY.md, "bonds break").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_breaking.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, lattice, measure, runs  # noqa: E402
from rotation.vectors import rotate  # noqa: E402

breaking = runs.load_simulation("07_breaking.py")

RADIUS = 5.0
ROUNDING_TOLERANCE = 1e-12
# The brief's, for L.
L_TOLERANCE = 1e-10
# Adding up the push in steps of 1e-3 over 12 time units, as in test_wheel_strain.py.
SUM_TOLERANCE = 1e-5
# A step is 0.2 % of the 3 crossings the push grows for, and a push that grows this slowly leaves the bend lagging a
# little: about (a crossing / 3 crossings)² of the wobble it would leave if sudden, a quarter of the bend, is 3 %.
SNAP_TOLERANCE = 0.03


class TheRule(unittest.TestCase):
    def test_only_a_spring_stretched_too_far_snaps(self):
        strains = np.array([0.0, 0.0009, 0.0011, -0.0011, -0.5])
        whole = breaking.still_whole(np.ones(5, dtype=bool), strains)
        self.assertEqual(whole.tolist(), [True, True, False, True, True])

    def test_a_snapped_spring_stays_snapped(self):
        whole = breaking.still_whole(np.array([True, False]), np.zeros(2))
        self.assertEqual(whole.tolist(), [True, False])


class ThePush(unittest.TestCase):
    def test_it_grows_steadily_and_is_then_held(self):
        self.assertEqual([breaking.strength(t, 0.5, 4.0) for t in (0.0, 2.0, 4.0, 9.0)], [0.0, 1.0, 2.0, 2.0])

    def test_the_turn_angle_is_the_push_added_up_twice(self):
        times = np.linspace(0.0, 12.0, 12001)
        for hold_from in (8.0, np.inf):
            alpha = np.array([breaking.strength(t, 0.01, hold_from) for t in times])
            omega = np.concatenate([[0.0], np.cumsum((alpha[1:] + alpha[:-1]) / 2.0 * np.diff(times))])
            angle = np.concatenate([[0.0], np.cumsum((omega[1:] + omega[:-1]) / 2.0 * np.diff(times))])
            for n in (3000, 8000, 12000):
                self.assertLess(abs(breaking.turned(times[n], 0.01, hold_from) - angle[n]), SUM_TOLERANCE)


class TheWheel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body = lattice.triangular_wheel(RADIUS)
        cls.crossing = breaking.wheel.crossing_time(cls.body)
        cls.rate = breaking.ramp_rate(cls.body, 3.0)
        cls.torn = breaking.spin_up(cls.body, cls.rate, 6.0 * cls.crossing)

    def test_the_first_snap_is_where_the_slow_solution_puts_it(self):
        predicted = breaking.predicted_snap(self.body, self.rate)
        self.assertLess(abs(self.torn["snap_alpha"] / predicted - 1.0), SNAP_TOLERANCE)

    # Spinning stretches springs too, so it can only bring the snap forward: hardly, for a quick push, and a lot for a
    # very slow one.
    def test_spinning_brings_the_predicted_snap_forward(self):
        bending_alone = breaking.bending_snap(self.body)
        quick, slow = (breaking.predicted_snap(self.body, breaking.ramp_rate(self.body, ramp)) / bending_alone
                       for ramp in (1.0, 30.0))
        self.assertTrue(0.99 < quick < 1.0, quick)
        self.assertLess(slow, 0.9)

    # The springs left pull along their bonds, and a snapped one pulls on nothing. The dashpots go with the springs.
    def test_L_is_what_the_push_gave_while_the_wheel_tears(self):
        self.assertGreater(np.sum(~self.torn["whole"][-1]), 20)
        self.assertLess(np.max(np.abs(self.torn["L"] - self.torn["L_given"])) / self.torn["L"][-1], L_TOLERANCE)

    def test_after_the_first_snap_the_push_is_held(self):
        self.assertLess(abs(self.torn["alpha"][-1] / self.torn["snap_alpha"] - 1.0), ROUNDING_TOLERANCE)

    def test_a_particle_with_no_springs_left_is_free(self):
        body = (np.array([[0.0, 0.0], [1.0, 0.0], [2.0, 0.0]]), np.ones(3), np.array([[0, 1], [1, 2]]))
        strains, whole = np.array([0.0005, 0.0020]), np.array([True, False])
        self.assertEqual(breaking.how_close_to_snapping(body, strains, whole).tolist(), [0.5, 0.5, 0.0])

    # Drawn, a turn of 0.01 is one of 0.01 × the factor, and every gap between particles keeps its true size.
    def test_only_the_turn_is_drawn_larger(self):
        positions, masses, bonds = self.body
        drawn = breaking.turned_further(self.body, rotate(positions, 0.01))
        self.assertLess(np.max(np.abs(drawn - rotate(positions, 0.01 * breaking.TURN_DRAWN))), ROUNDING_TOLERANCE)
        torn = self.torn["frames"][-1]
        gaps, drawn_gaps = (forces.bond_lengths(p, bonds) for p in (torn, breaking.turned_further(self.body, torn)))
        self.assertLess(np.max(np.abs(drawn_gaps - gaps)), ROUNDING_TOLERANCE)

    def test_a_weaker_push_leaves_it_whole(self):
        hold_from = 0.8 * self.torn["snap_alpha"] / self.rate
        run = breaking.spin_up(self.body, self.rate, 6.0 * self.crossing, hold_from=hold_from)
        self.assertTrue(np.all(run["whole"]))
        self.assertTrue(np.isnan(run["snap_alpha"]))
        # Whole, it ends with the rigid wheel's L = I ω, ω the push added up; its stretch is under 0.1 %.
        omega = self.rate * hold_from * (run["times"][-1] - hold_from / 2.0)
        I = measure.moment_of_inertia(self.body[0], self.body[1])
        self.assertLess(abs(run["L"][-1] / (I * omega) - 1.0), 1e-3)

    def test_half_the_time_step_snaps_it_at_the_same_push(self):
        finer = breaking.spin_up(self.body, self.rate, 6.0 * self.crossing, dt=breaking.wheel.DT / 2.0,
                                 stop_at_first_snap=True)
        one_step = self.rate * breaking.wheel.DT
        self.assertLess(abs(finer["snap_alpha"] - self.torn["snap_alpha"]), 1.5 * one_step)


if __name__ == "__main__":
    unittest.main()
