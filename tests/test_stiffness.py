"""Simulation 3, the stiffness sweep, on a small rod: what stiffer springs do to the spin-up time and the final spin,
with dashpots that grow with them and with dashpots that don't (docs/SHOWING.md, "Simulation 3").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_stiffness.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import integrator, lattice, measure, predict, runs  # noqa: E402

sweep = runs.load_simulation("03_stiffness.py")

BODY = lattice.triangular_rod(8, 4)
FAR = lattice.last_columns(8, 4, 2)
# Small enough that the springs stay linear, so the scaling is exact.
J = np.array([0.0, 1e-4])
# The small rod wobbles at about 0.23, so c = 5 damps it about as the 40 × 6 rod is at c = 50 (c ω / 2, about a half).
C = 5.0
STIFFER = 25.0
FASTER = 5.0
# The brief's 0.1 % for the final spin.
FINAL_OMEGA_TOLERANCE = 1e-3
CONSERVATION_TOLERANCE = 1e-10


class StifferRods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.soft = sweep.settle(BODY, J, FAR, 1.0, C, 150.0)
        cls.growing = sweep.settle(BODY, J, FAR, STIFFER, C * FASTER, 150.0 / FASTER)
        cls.fixed = sweep.settle(BODY, J, FAR, STIFFER, C, 150.0)

    # Every rate scales as √k, so it is the same rod on a faster clock, to the time between samples.
    def test_with_growing_dashpots_it_spins_up_root_k_sooner(self):
        sample = sweep.SAMPLE_EVERY / FASTER
        self.assertLess(abs(self.growing["spun_up"] - self.soft["spun_up"] / FASTER), 1.01 * sample)

    # A slow wobble dies at c ω² / 2k, and ω² grows as k, so stiffness alone doesn't calm it.
    def test_with_fixed_dashpots_it_hardly_spins_up_sooner(self):
        self.assertGreater(self.fixed["spun_up"], self.soft["spun_up"] / 2.0)

    def test_every_rod_ends_at_the_same_spin(self):
        for rod in (self.soft, self.growing, self.fixed):
            self.assertIsNotNone(rod["settled"])
            self.assertLess(abs(rod["omega_final"] - 1.0), FINAL_OMEGA_TOLERANCE)

    def test_L_is_kept_in_each(self):
        for rod in (self.soft, self.growing, self.fixed):
            self.assertLess(rod["L_drift"], CONSERVATION_TOLERANCE)

    def test_the_modes_give_the_same_spin_up_times(self):
        for rod, k, c in ((self.soft, 1.0, C), (self.growing, STIFFER, C * FASTER), (self.fixed, STIFFER, C)):
            sample = sweep.SAMPLE_EVERY / np.sqrt(k)
            predicted = sweep.spun_up_from_modes(BODY, J, FAR, k, c, 150.0 / (c / C), sample)
            self.assertLess(abs(rod["spun_up"] - predicted), 1.01 * sample, (k, c))


class TheArrival(unittest.TestCase):
    def test_the_push_arrives_root_k_sooner(self):
        soft, stiff = (sweep.arrivals(BODY, J, 31, k, crossing=8.0) for k in (1.0, STIFFER))
        self.assertTrue(np.all(np.diff(soft) > 0.0))
        self.assertLess(np.max(np.abs(stiff * FASTER - soft)), 1.01 * sweep.DT)


class ThePatchsSpinFromTheModes(unittest.TestCase):
    # The same numbers as fitting the patch to every particle's predicted velocity, without keeping them all.
    def test_it_is_the_fit_to_the_predicted_velocities(self):
        rest, masses, bonds = BODY
        masses = masses * np.linspace(0.5, 2.0, len(masses))
        start = integrator.impulse(np.zeros_like(rest), masses, 0, np.array([0.03, 0.1]))
        times = np.linspace(0.0, 40.0, 4500)
        velocities = predict.velocities_from_modes(rest, start, masses, bonds, 2.0, C, times)
        expected = measure.omegas(np.broadcast_to(rest, velocities.shape), velocities, masses, FAR)
        found = predict.omega_from_modes(rest, start, masses, bonds, 2.0, C, times, FAR)
        self.assertLess(np.max(np.abs(found - expected)), 1e-13)


if __name__ == "__main__":
    unittest.main()
