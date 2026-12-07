"""The dashpots solved together (docs/research/INTEGRATOR.md, scheme D), and the modes' prediction they are checked
against: a small push's velocities, each mode decaying on its own (docs/METHOD.md, "Two times").

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_joint_dashpots.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, predict, runs  # noqa: E402
from rotation.vectors import rotate  # noqa: E402

K = 1.0
DT = 0.05
C_STRONG = 50.0
# A rounding-level check of a few hundred terms of size about 1.
ROUNDING_TOLERANCE = 1e-12
# The brief's tolerance for P and L, relative ("Checks" in project.md).
CONSERVATION_TOLERANCE = 1e-10
# Two second-order schemes: halving dt quarters the gap between them, the window allowing for the next term.
ORDER_RATIO_LOW = 3.5
ORDER_RATIO_HIGH = 4.5
# The settling drawn on a figure: the far end's spin within 1 % of J·d / I of its prediction at every moment.
SETTLING_TOLERANCE = 1e-2


# A 5 × 3 rod a little out of shape and moving at random, its masses unequal: nothing left to cancel by symmetry.
def jiggled_rod():
    positions, masses, bonds = lattice.triangular_rod(5, 3)
    random = np.random.default_rng(7)
    moved = positions + random.uniform(-0.05, 0.05, positions.shape)
    return positions, moved, random.uniform(-1.0, 1.0, positions.shape), random.uniform(0.5, 2.0, len(masses)), bonds


def stretching_speeds(positions, velocities, bonds):
    along = forces.bond_vectors(positions, bonds) / forces.bond_lengths(positions, bonds)[:, None]
    return np.sum(along * (velocities[bonds[:, 1]] - velocities[bonds[:, 0]]), axis=1)


class TheJointKick(unittest.TestCase):
    def test_it_keeps_momentum_and_angular_momentum_out_of_shape_too(self):
        rest, positions, velocities, masses, bonds = jiggled_rod()
        matrix = forces.joint_dashpot_matrix(rest, masses, bonds, C_STRONG, DT)
        kicked = forces.joint_dashpot_kick(positions, velocities, masses, bonds, matrix)
        self.assertGreater(np.max(np.abs(kicked - velocities)), 0.1)
        self.assertLess(np.max(np.abs(measure.momentum(kicked - velocities, masses))), ROUNDING_TOLERANCE)
        point = np.array([3.0, -2.0])
        self.assertLess(abs(measure.angular_momentum_about(point, positions, kicked - velocities, masses)),
                        ROUNDING_TOLERANCE)

    def test_on_one_bond_it_is_the_one_bond_kick(self):
        positions, _, bonds = lattice.dumbbell(1.5)
        masses = np.array([1.0, 3.0])
        velocities = np.array([[0.3, -0.2], [-0.1, 0.4]])
        matrix = forces.joint_dashpot_matrix(positions, masses, bonds, 2.0, DT)
        joint = forces.joint_dashpot_kick(positions, velocities, masses, bonds, matrix)
        alone = forces.dashpot_kick(positions, velocities, masses, bonds, 2.0, DT)
        self.assertLess(np.max(np.abs(joint - alone)), ROUNDING_TOLERANCE)

    # The exact solution doesn't care how the time is cut up; taking the bonds in turn does.
    def test_two_half_kicks_are_one_whole_kick(self):
        rest, _, velocities, masses, bonds = jiggled_rod()
        whole = forces.joint_dashpot_matrix(rest, masses, bonds, C_STRONG, DT)
        half = forces.joint_dashpot_matrix(rest, masses, bonds, C_STRONG, DT / 2)
        once = forces.joint_dashpot_kick(rest, velocities, masses, bonds, whole)
        twice = forces.joint_dashpot_kick(rest, velocities, masses, bonds, half)
        twice = forces.joint_dashpot_kick(rest, twice, masses, bonds, half)
        self.assertLess(np.max(np.abs(once - twice)), ROUNDING_TOLERANCE)

    def test_a_long_kick_stops_every_bonds_stretching(self):
        rest, _, velocities, masses, bonds = jiggled_rod()
        matrix = forces.joint_dashpot_matrix(rest, masses, bonds, C_STRONG, 10.0)
        kicked = forces.joint_dashpot_kick(rest, velocities, masses, bonds, matrix)
        self.assertLess(np.max(np.abs(stretching_speeds(rest, kicked, bonds))), ROUNDING_TOLERANCE)

    # The matrix comes from the rest shape once, and still holds when the body has turned.
    def test_a_turned_body_is_kicked_the_same_way_turned(self):
        rest, _, velocities, masses, bonds = jiggled_rod()
        matrix = forces.joint_dashpot_matrix(rest, masses, bonds, C_STRONG, DT)
        straight = forces.joint_dashpot_kick(rest, velocities, masses, bonds, matrix)
        turned = forces.joint_dashpot_kick(rotate(rest, 1.1), rotate(velocities, 1.1), masses, bonds, matrix)
        self.assertLess(np.max(np.abs(turned - rotate(straight, 1.1))), ROUNDING_TOLERANCE)


class TheJointStep(unittest.TestCase):
    J = np.array([0.0, 1e-4])

    def pushed(self, joint_dashpots, c, dt, until):
        positions, masses, bonds = lattice.triangular_rod(8, 4)
        velocities = integrator.impulse(np.zeros_like(positions), masses, 0, self.J)
        return runs.run_frames(positions, velocities, masses, bonds, K, c, dt, until, every=0.5,
                               progress_label="test", joint_dashpots=joint_dashpots)

    def test_L_is_kept_through_the_settling(self):
        L = self.pushed(True, C_STRONG, DT, 50.0)["L"]
        self.assertLess(np.max(np.abs(L / L[0] - 1.0)), CONSERVATION_TOLERANCE)

    # Both schemes solve the same equations, so as dt shrinks they meet, as dt².
    def test_it_meets_the_bond_by_bond_step_as_dt_shrinks(self):
        gaps = []
        for dt in (0.0125, 0.00625):
            joint, in_turn = (self.pushed(together, 5.0, dt, 5.0)["frames"][-1] for together in (True, False))
            gaps.append(np.max(np.abs(joint - in_turn)))
        self.assertGreater(gaps[0] / gaps[1], ORDER_RATIO_LOW)
        self.assertLess(gaps[0] / gaps[1], ORDER_RATIO_HIGH)

    # What the bond-by-bond step gets wrong at this c and dt: the path of the settling itself.
    def test_at_strong_damping_the_far_end_follows_the_modes(self):
        run = self.pushed(True, C_STRONG, DT, 100.0)
        rest, masses, bonds = lattice.triangular_rod(8, 4)
        predicted = predict.velocities_from_modes(rest, run["velocities"][0], masses, bonds, K, C_STRONG, run["times"])
        far = lattice.last_columns(8, 4, 2)
        centre = measure.centre_of_mass(rest, masses)
        J_d_over_I = predict.omega_from_impulse(rest[0] - centre, self.J, measure.moment_of_inertia(rest, masses))
        stepped = measure.omegas(run["frames"], run["velocities"], masses, far)
        modes = measure.omegas(np.broadcast_to(rest, predicted.shape), predicted, masses, far)
        self.assertGreater(np.max(np.abs(modes / J_d_over_I - 1.0)), 0.5)
        self.assertLess(np.max(np.abs(stepped - modes)) / abs(J_d_over_I), SETTLING_TOLERANCE)

    def test_switching_dashpots_cannot_be_solved_together(self):
        positions, masses, bonds = lattice.dumbbell(1.0)
        with self.assertRaises(ValueError):
            runs.run_frames(positions, np.zeros_like(positions), masses, bonds, K, 1.0, DT, 1.0, 0.5, "test",
                            switch_on_strain=1e-3, joint_dashpots=True)


# e^A by its series on A / 2²⁰, squared 20 times: slow and plain, sharing nothing with the closed form it checks.
def matrix_exponential(A):
    small = A / 2.0 ** 20
    result = np.eye(2) + small + small @ small / 2.0
    for _ in range(20):
        result = result @ result
    return result


class TheModesPrediction(unittest.TestCase):
    # One wobble, ẍ + (c/k) ω² ẋ + ω² x = 0: swinging, critical (c = 2k / ω) and creeping.
    def test_each_wobble_is_a_damped_oscillator(self):
        squared = 2.0
        for c in (0.3, 2.0 / np.sqrt(squared), 9.0):
            for t in (0.0, 0.7, 5.0):
                exact = matrix_exponential(np.array([[0.0, 1.0], [-squared, -c * squared]]) * t)[1, 1]
                found = predict.damped_mode_speeds(np.array([squared]), c, np.array([t]))[0, 0]
                self.assertLess(abs(found - exact), 1e-8, (c, t))

    def test_it_starts_at_the_push_and_ends_as_the_rigid_body(self):
        rest, masses, bonds = lattice.triangular_rod(5, 3)
        masses = masses * np.linspace(0.5, 2.0, len(masses))
        J = np.array([0.03, 0.1])
        start = integrator.impulse(np.zeros_like(rest), masses, 0, J)
        first, last = predict.velocities_from_modes(rest, start, masses, bonds, 2.0, 5.0, np.array([0.0, 1e4]))
        self.assertLess(np.max(np.abs(first - start)), ROUNDING_TOLERANCE)
        rigid = predict.rigid_velocities_after_impulse(rest, masses, 0, J)
        self.assertLess(np.max(np.abs(last - rigid)), ROUNDING_TOLERANCE)


class TheTimes(unittest.TestCase):
    TIMES = np.arange(6.0)

    def test_the_spin_up_is_the_last_time_outside_the_band(self):
        ratios = np.array([0.0, 1.05, 2.0, 0.85, 1.09, 1.0])
        self.assertEqual(measure.last_time_outside(self.TIMES, ratios, 1.0, 0.1), 3.0)

    def test_one_that_ends_outside_has_not_spun_up(self):
        ratios = np.array([0.0, 1.0, 1.0, 1.0, 1.0, 1.2])
        self.assertIsNone(measure.last_time_outside(self.TIMES, ratios, 1.0, 0.1))


if __name__ == "__main__":
    unittest.main()
