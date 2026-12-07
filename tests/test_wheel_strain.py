"""Simulation 7's wheel, on a small one: the push grows as asked and turns with the wheel, L follows the torque, and a
sudden push bends the wheel more than a gentle one (docs/SHOWING.md, "Simulation 7").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_wheel_strain.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, lattice, measure, predict, runs  # noqa: E402
from rotation.vectors import rotate  # noqa: E402

wheel = runs.load_simulation("07_wheel_strain.py")

RADIUS = 5.0
ROUNDING_TOLERANCE = 1e-12
# The turn angle is checked by adding up the growth in steps of 1e-3 over 12 time units: the trapezoid rule's error is
# about step² × the change in slope, far below this.
SUM_TOLERANCE = 1e-5
# The hard push turns the wheel by 0.18 rad and spins it to ωR = 0.03, which stretches it by about (ωR)² / 3 = 3e-4 and
# lengthens the lever arms as much. A push that didn't turn along would lose about 5e-3 of L.
TURNING_TOLERANCE = 1e-3
# Twice a tiny push: positions a few spacings from the centre round at about 1e-15, against a stretch of about 1e-9.
LINEAR_TOLERANCE = 1e-5


class ThePush(unittest.TestCase):
    def test_it_grows_smoothly_from_nothing_and_then_stays(self):
        self.assertEqual(wheel.growth(0.0, 8.0), 0.0)
        self.assertLess(abs(wheel.growth(4.0, 8.0) - 0.5), ROUNDING_TOLERANCE)
        self.assertEqual((wheel.growth(8.0, 8.0), wheel.growth(50.0, 8.0)), (1.0, 1.0))

    def test_a_sudden_one_is_there_at_once(self):
        self.assertEqual((wheel.growth(0.0, 0.0), wheel.growth(1.0, 0.0)), (1.0, 1.0))

    # The angle is the growth added up twice, as α = 1 at full strength.
    def test_the_turn_angle_is_the_growth_added_up_twice(self):
        for rise in (0.0, 8.0):
            times = np.linspace(0.0, 12.0, 12001)
            alpha = np.array([wheel.growth(t, rise) for t in times])
            omega = np.concatenate([[0.0], np.cumsum((alpha[1:] + alpha[:-1]) / 2.0 * np.diff(times))])
            angle = np.concatenate([[0.0], np.cumsum((omega[1:] + omega[:-1]) / 2.0 * np.diff(times))])
            for n in (3000, 8000, 12000):
                self.assertLess(abs(wheel.turned(times[n], rise) - angle[n]), SUM_TOLERANCE, (rise, times[n]))

    def test_L_follows_the_torque_while_the_wheel_turns_and_it_never_slides(self):
        alpha, until = 1e-4, 60.0
        body = lattice.triangular_wheel(RADIUS)
        run = wheel.spin_up(body, alpha, 0.0, until, 0.5)
        L = alpha * until * measure.moment_of_inertia(body[0], body[1])
        self.assertLess(abs(run["L"][-1] / L - 1.0), TURNING_TOLERANCE)
        self.assertLess(np.max(np.abs(measure.momentum(run["velocities"][-1], body[1]))), ROUNDING_TOLERANCE)


class TheBend(unittest.TestCase):
    # An even shear, whichever way it points, bends every particle inside alike, by the shear strain itself.
    def test_an_even_shear_gives_its_own_strain_in_every_direction(self):
        positions, _, bonds = lattice.triangular_wheel(RADIUS)
        rim = lattice.edge_particles(len(positions), bonds)
        inside = np.setdiff1d(np.arange(len(positions)), rim)
        shear = 1e-7
        for angle in (0.0, 0.3, 1.0):
            turned = rotate(positions, angle)
            sheared = rotate(turned + shear * turned[:, ::-1], -angle)
            strains = forces.bond_strain(sheared, bonds, forces.rest_lengths(positions, bonds))
            bend = measure.local_bend(len(positions), bonds, strains)
            self.assertLess(np.max(np.abs(bend[inside] / shear - 1.0)), 1e-6)


class TheSpinUps(unittest.TestCase):
    def setUp(self):
        self.body = lattice.triangular_wheel(RADIUS)
        self.crossing = wheel.crossing_time(self.body)

    # R / v_T, the shear speed √(3/8): a sideways push runs from the rim to the centre as a shear wave.
    def test_a_crossing_is_from_the_rim_to_the_centre_at_the_shear_speed(self):
        self.assertLess(abs(self.crossing * np.sqrt(3.0 / 8.0) / wheel.radius_by_mass(self.body) - 1.0),
                        ROUNDING_TOLERANCE)

    # A smooth disc's I is M R² / 2, so its radius comes back from its mass and I. The wheel's is close to the one asked.
    def test_the_radius_by_mass(self):
        self.assertLess(abs(wheel.radius_by_mass(self.body) / RADIUS - 1.0), 0.01)

    def test_twice_the_push_bends_it_twice_as_much(self):
        once, twice = (wheel.largest_stretch(self.body, alpha, 1.0, wheel.C_WEAK) for alpha in (1e-10, 2e-10))
        self.assertLess(abs(twice / once - 2.0), LINEAR_TOLERANCE)

    # Gentle enough, it bends as the slow spin-up's exact solution says, with or without dashpots; a sudden push bends
    # it more.
    def test_a_sudden_push_bends_it_more_than_a_gentle_one(self):
        exact = wheel.exact_stretch(self.body, wheel.ALPHA)
        for c in (0.0, wheel.C_WEAK):
            self.assertLess(abs(wheel.largest_stretch(self.body, wheel.ALPHA, 10.0, c) / exact - 1.0), 0.01, c)
            self.assertGreater(wheel.largest_stretch(self.body, wheel.ALPHA, 0.0, c) / exact, 1.1, c)

    def test_the_briefs_line(self):
        # αR² / 2v_L², with v_L² = 9/8.
        self.assertLess(abs(predict.briefs_strain(2.0, 3.0, 1.0) - 8.0), ROUNDING_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
