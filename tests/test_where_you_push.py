"""Simulation 4, where you push, on a small rod: the final spin follows the lever arm, a push through the centre only
slides it, and the slide is the same everywhere (docs/SHOWING.md, "Simulation 4").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_where_you_push.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import lattice, measure, runs  # noqa: E402

where = runs.load_simulation("04_where_you_push.py")

N_ALONG, N_ACROSS = 8, 4
BODY = lattice.triangular_rod(N_ALONG, N_ACROSS)
ENDS = where.end_patches(N_ALONG, N_ACROSS, 2)
J = 1e-4
# As in test_stiffness.py: damps the small rod about as c = 50 does the 40 × 6 one.
C = 5.0
UNTIL = 150.0
# The brief's 0.1 % for the final spin, here of the spin a push at the end gives: through the centre there is none.
FINAL_OMEGA_TOLERANCE = 1e-3
CONSERVATION_TOLERANCE = 1e-10


class ThePushes(unittest.TestCase):
    # Odd rows sit half a spacing along, so the centre is at 3.75: a quarter of the push on column 3, the rest on 4.
    def test_through_the_centre_is_shared_by_its_two_neighbours(self):
        self.assertEqual(where.centre_push(BODY, N_ALONG), ((3, 0.25), (4, 0.75)))

    def test_a_shared_push_puts_in_all_of_J_and_no_L(self):
        rest, masses, _ = BODY
        velocities = where.pushed_velocities(BODY, where.centre_push(BODY, N_ALONG), J)
        P = measure.momentum(velocities, masses)
        self.assertLess(np.max(np.abs(P - [0.0, J])), CONSERVATION_TOLERANCE * J)
        self.assertLess(abs(measure.angular_momentum(rest, velocities, masses)), CONSERVATION_TOLERANCE * J)

    def test_lever_arms_are_measured_from_the_centre(self):
        self.assertEqual(where.lever_arm(BODY, ((0, 1.0),)), -3.75)
        self.assertEqual(where.lever_arm(BODY, ((7, 1.0),)), 3.25)
        self.assertEqual(where.lever_arm(BODY, where.centre_push(BODY, N_ALONG)), 0.0)


class TheEnds(unittest.TestCase):
    def test_each_end_is_its_outermost_columns(self):
        columns = [sorted(set((end % N_ALONG).tolist())) for end in ENDS]
        self.assertEqual(columns, [[0, 1], [6, 7]])
        for end in ENDS:
            self.assertEqual(len(set(end.tolist())), 2 * N_ACROSS)


class WhereItEnds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pushes = (((0, 1.0),), ((2, 1.0),), where.centre_push(BODY, N_ALONG), ((7, 1.0),))
        cls.results = [where.settle(BODY, push, J, ENDS, C, UNTIL) for push in pushes]

    def test_both_ends_turn_at_J_d_over_I(self):
        rest, masses, _ = BODY
        per_arm = J / measure.moment_of_inertia(rest, masses)
        for result, d in zip(self.results, (-3.75, -1.75, 0.0, 3.25)):
            self.assertIsNotNone(result["settled"])
            for omega in result["omega_ends"]:
                self.assertLess(abs(omega - per_arm * d), FINAL_OMEGA_TOLERANCE * per_arm * 3.75, d)

    # The centre of mass only knows how hard the push was: V = J / M.
    def test_every_rod_slides_as_fast(self):
        for result in self.results:
            self.assertLess(np.max(np.abs(result["V"] - [0.0, J / 32.0])), CONSERVATION_TOLERANCE * J)

    def test_L_is_kept_in_each(self):
        for result in self.results:
            self.assertLess(result["L_drift"], CONSERVATION_TOLERANCE * J)


if __name__ == "__main__":
    unittest.main()
