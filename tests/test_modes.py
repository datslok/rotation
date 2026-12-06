"""Tests of rotation/modes.py: a body's ways of wobbling, and the slowest one's period.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_modes.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import lattice, modes  # noqa: E402

ROUNDING_TOLERANCE = 1e-12

# docs/research/LATTICE.md gives the 40 × 6 rod's slowest bending frequency to 4 digits: 0.01955.
LATTICE_SLOWEST_FREQUENCY = 0.01955
FOUR_DIGITS = 5e-4


class TheModes(unittest.TestCase):
    # Two masses on one spring: a single wobble at ω = √(k (1/m₁ + 1/m₂)).
    def test_a_dumbbell_wobbles_at_the_spring_frequency(self):
        positions, _, bonds = lattice.dumbbell(1.5)
        masses = np.array([1.0, 3.0])
        k = 2.0
        expected = 2.0 * np.pi / np.sqrt(k * (1.0 + 1.0 / 3.0))
        period = modes.slowest_wobble_period(positions, masses, bonds, k)
        self.assertLess(abs(period - expected) / expected, ROUNDING_TOLERANCE)

    def test_the_rods_slowest_wobble_is_the_bending_found_in_the_research(self):
        positions, masses, bonds = lattice.triangular_rod(40, 6)
        frequency = 2.0 * np.pi / modes.slowest_wobble_period(positions, masses, bonds, 1.0)
        self.assertLess(abs(frequency - LATTICE_SLOWEST_FREQUENCY) / LATTICE_SLOWEST_FREQUENCY, FOUR_DIGITS)

    # Every frequency scales as √(k/m), so four times stiffer halves the period.
    def test_a_stiffer_body_wobbles_faster_as_the_root_of_k(self):
        positions, masses, bonds = lattice.triangular_rod(8, 4)
        soft = modes.slowest_wobble_period(positions, masses, bonds, 1.0)
        stiff = modes.slowest_wobble_period(positions, masses, bonds, 4.0)
        self.assertLess(abs(soft / stiff - 2.0), ROUNDING_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
