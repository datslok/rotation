"""Simulation 1, the dumbbell (sims/01_dumbbell.py): L steps at the push and stays, the breathing settles, and ω
ends at the settled, stretched shape's L / I (docs/THEORY.md, simulation 1).

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_dumbbell.py
"""

import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from rotation import predict  # noqa: E402

# A script's name can't start with a digit in an import, so it is loaded by path.
_spec = importlib.util.spec_from_file_location("dumbbell_sim", REPO / "sims" / "01_dumbbell.py")
dumbbell_sim = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dumbbell_sim)

# The brief's precision for L.
L_TOLERANCE = 1e-10
# Settled means the wobble's kinetic energy stayed under the line, 1e-9 of the push's energy J² / 2m, for half a
# breathing period, so its peak ½ μ A² ω_b² did too, with ω_b² = k / μ: the breathing's amplitude A is under
# √(2 line / k) = 3.2e-6 here. ω = L / (μ ℓ²) then moves by at most 2A / ℓ = 6.3e-6. Verlet's own error in the
# settled circle is of order (ω dt)² = 1e-6 (an estimate). Together, under 1e-5.
FINAL_OMEGA_TOLERANCE = 1e-5


def relative_difference(a, b):
    return abs(a - b) / abs(b)


class TheDumbbellRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = dumbbell_sim.run()

    def test_L_is_zero_before_the_push_and_J_times_d_from_it_on(self):
        t, L = self.result["t"], self.result["L"]
        before = t < dumbbell_sim.PUSH_AT
        self.assertTrue(np.all(L[before] == 0.0))
        J_d = self.result["L_pushed"]
        self.assertGreater(J_d, 0.0)
        self.assertLess(np.max(np.abs(L[~before] - J_d)) / J_d, L_TOLERANCE)

    def test_L_pushed_is_the_lever_arm_times_J(self):
        # The right mass pushed up, half a length from the centre: L = J ℓ / 2.
        expected = dumbbell_sim.J * dumbbell_sim.LENGTH / 2.0
        self.assertLess(relative_difference(self.result["L_pushed"], expected), L_TOLERANCE)

    def test_it_settles(self):
        self.assertIsNotNone(self.result["settled_at"])

    def test_omega_ends_at_the_settled_shapes_not_the_rest_shapes(self):
        settled = predict.dumbbell_settled_omega(self.result["L_pushed"], self.result["masses"], dumbbell_sim.K,
                                                 dumbbell_sim.LENGTH)
        final = self.result["omega"][-1]
        self.assertLess(relative_difference(final, settled), FINAL_OMEGA_TOLERANCE)
        rest_shape = self.result["omega_rest_shape"]
        self.assertGreater(relative_difference(final, rest_shape), 100 * FINAL_OMEGA_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
