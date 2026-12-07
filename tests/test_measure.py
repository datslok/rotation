"""Tests of rotation/measure.py: centre of mass, P, L, I, the best-fit slide and turn, the energy split; and the
far end's patch from rotation/lattice.py.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_measure.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, predict  # noqa: E402
from rotation.vectors import rotate  # noqa: E402

# Sums of a few hundred terms of size about 1 cancel to rounding.
ROUNDING_TOLERANCE = 1e-12

# Second order: halving dt quarters the energy error. The window allows for the next term at these step sizes.
ORDER_RATIO_LOW = 3.5
ORDER_RATIO_HIGH = 4.5

SEED = 20261206
DT = 0.05


# Two masses, 1 at (0, 0) and 3 at (4, 0), moving apart and sideways; the expected values are worked by hand.
def hand_dumbbell():
    positions = np.array([[0.0, 0.0], [4.0, 0.0]])
    velocities = np.array([[0.0, -1.0], [1.0, 1.0]])
    masses = np.array([1.0, 3.0])
    return positions, velocities, masses


def random_body():
    generator = np.random.default_rng(SEED)
    positions = generator.standard_normal((12, 2))
    velocities = generator.standard_normal((12, 2))
    masses = generator.uniform(0.5, 2.0, 12)
    return positions, velocities, masses


def rigid_motion(positions, masses, V, omega):
    offsets = positions - measure.centre_of_mass(positions, masses)
    return V + omega * np.column_stack((-offsets[:, 1], offsets[:, 0]))


class ByHand(unittest.TestCase):
    # R = (1·0 + 3·4) / 4 = 3; P = 1·(0, −1) + 3·(1, 1) = (3, 2).
    def test_the_centre_of_mass_and_the_momentum(self):
        positions, velocities, masses = hand_dumbbell()
        self.assertEqual(measure.centre_of_mass(positions, masses).tolist(), [3.0, 0.0])
        self.assertEqual(measure.momentum(velocities, masses).tolist(), [3.0, 2.0])

    # About R = (3, 0): offsets (−3, 0) and (1, 0). I = 1·9 + 3·1 = 12.
    # L = 1·((−3)(−1) − 0·0) + 3·(1·1 − 0·1) = 3 + 3 = 6.
    def test_L_and_I_are_about_the_centre_of_mass(self):
        positions, velocities, masses = hand_dumbbell()
        self.assertEqual(measure.moment_of_inertia(positions, masses), 12.0)
        self.assertEqual(measure.angular_momentum(positions, velocities, masses), 6.0)

    # Kinetic: ½·1·1 + ½·3·2 = 3.5. Rigid: ½·4·|(3, 2)/4|² + ½·12·(6/12)² = 13/8 + 3/2 = 3.125.
    def test_the_kinetic_and_rigid_energies(self):
        positions, velocities, masses = hand_dumbbell()
        self.assertEqual(measure.kinetic_energy(velocities, masses), 3.5)
        self.assertEqual(measure.rigid_energy(positions, velocities, masses), 3.125)

    # The wobble is the kinetic energy the rigid slide and turn don't account for: 3.5 − 3.125.
    def test_the_wobble_energy_is_the_kinetic_energy_left_over(self):
        positions, velocities, masses = hand_dumbbell()
        self.assertEqual(measure.wobble_energy(positions, velocities, masses), 0.375)

    # A stretched body at rest holds spring energy, but nothing wobbles: the steady stretch is not wobble.
    def test_a_stretch_alone_is_no_wobble(self):
        positions, masses, bonds = lattice.dumbbell(2.0)
        positions[1, 0] = 2.5
        self.assertEqual(measure.wobble_energy(positions, np.zeros_like(positions), masses), 0.0)

    # Rest length 2 stretched to 2.5 with k = 3: ½·3·0.5² = 0.375.
    def test_the_spring_energy(self):
        positions, _, bonds = lattice.dumbbell(2.0)
        rest = forces.rest_lengths(positions, bonds)
        positions[1, 0] = 2.5
        self.assertEqual(measure.spring_energy(positions, bonds, rest, 3.0), 0.375)


class TheRigidFit(unittest.TestCase):
    # An independent route: numpy's general least squares, each row weighted by √m, against the closed form.
    def test_it_matches_a_general_least_squares_fit_weighted_by_mass(self):
        positions, velocities, masses = random_body()
        offsets = positions - measure.centre_of_mass(positions, masses)
        design = np.zeros((2 * len(masses), 3))
        design[0::2, 0] = 1.0
        design[1::2, 1] = 1.0
        design[0::2, 2] = -offsets[:, 1]
        design[1::2, 2] = offsets[:, 0]
        weights = np.repeat(np.sqrt(masses), 2)
        expected, *_ = np.linalg.lstsq(design * weights[:, None], velocities.ravel() * weights, rcond=None)
        V, omega = measure.rigid_fit(positions, velocities, masses)
        self.assertLess(np.max(np.abs(np.append(V, omega) - expected)), ROUNDING_TOLERANCE)

    def test_a_rigid_motion_comes_back_exactly_with_no_wobble(self):
        positions, masses, _ = lattice.triangular_rod(8, 4)
        velocities = rigid_motion(positions, masses, np.array([0.3, -0.2]), 0.07)
        V, omega = measure.rigid_fit(positions, velocities, masses)
        self.assertLess(np.max(np.abs(V - np.array([0.3, -0.2]))), ROUNDING_TOLERANCE)
        self.assertLess(abs(omega - 0.07), ROUNDING_TOLERANCE)
        self.assertLess(abs(measure.wobble_energy(positions, velocities, masses)), ROUNDING_TOLERANCE)

    # The case that misled the first definition of the spin-up time (docs/THEORY.md): the whole body's ω is
    # J·d / I at once, while the far end has not moved.
    def test_right_after_a_push_the_whole_body_turns_but_the_far_end_does_not(self):
        positions, masses, _ = lattice.triangular_rod(40, 6)
        J = np.array([0.0, 1.0])
        velocities = integrator.impulse(np.zeros_like(positions), masses, 0, J)
        lever = positions[0] - measure.centre_of_mass(positions, masses)
        expected = predict.omega_from_impulse(lever, J, measure.moment_of_inertia(positions, masses))
        _, omega = measure.rigid_fit(positions, velocities, masses)
        far = lattice.last_columns(40, 6, 5)
        _, far_omega = measure.rigid_fit(positions[far], velocities[far], masses[far])
        self.assertLess(abs(omega - expected) / abs(expected), ROUNDING_TOLERANCE)
        self.assertEqual(far_omega, 0.0)


class TheFarEnd(unittest.TestCase):
    def test_the_last_columns_are_those_furthest_along_the_rod(self):
        positions, _, _ = lattice.triangular_rod(10, 3)
        patch = lattice.last_columns(10, 3, 2)
        self.assertEqual(patch.tolist(), [8, 9, 18, 19, 28, 29])
        self.assertEqual(patch.dtype, np.int64)
        self.assertTrue(np.all(positions[patch, 0] >= 8.0))


class TheBestFitTurn(unittest.TestCase):
    # A body of unequal masses at random places (a fixed seed), slid and turned as a whole.
    def body(self):
        generator = np.random.default_rng(SEED)
        return generator.normal(size=(7, 2)), generator.uniform(0.5, 2.0, size=7)

    def test_a_rigid_slide_and_turn_comes_back_exactly(self):
        rest, masses = self.body()
        shift, angle = np.array([2.0, -1.0]), 0.3
        centre = measure.centre_of_mass(rest, masses)
        moved = centre + shift + rotate(rest - centre, angle)
        found_shift, found_angle = measure.best_fit_turn(rest, moved, masses)
        self.assertLess(np.max(np.abs(found_shift - shift)), ROUNDING_TOLERANCE)
        self.assertLess(abs(found_angle - angle), ROUNDING_TOLERANCE)

    def test_an_even_stretch_does_not_turn_it(self):
        # Growing every distance from the centre by the same factor is pure deformation, with no turn in it.
        rest, masses = self.body()
        centre = measure.centre_of_mass(rest, masses)
        moved = centre + rotate(1.01 * (rest - centre), -0.2)
        _, found_angle = measure.best_fit_turn(rest, moved, masses)
        self.assertLess(abs(found_angle + 0.2), ROUNDING_TOLERANCE)

    def test_it_is_the_least_squares_angle_weighted_by_mass(self):
        # For an uneven deformation the weighting matters. At the best angle, the misfit Σ m |b − R(θ) a|² has zero
        # slope: Σ m b · R(θ + π/2) a = 0.
        rest, masses = self.body()
        moved = rest + 0.3 * np.random.default_rng(SEED + 1).normal(size=rest.shape)
        _, angle = measure.best_fit_turn(rest, moved, masses)
        a = rest - measure.centre_of_mass(rest, masses)
        b = moved - measure.centre_of_mass(moved, masses)
        slope = np.sum(masses * np.sum(b * rotate(a, angle + np.pi / 2.0), axis=1))
        self.assertLess(abs(slope), ROUNDING_TOLERANCE)


class TheDeformation(unittest.TestCase):
    def setUp(self):
        self.rest, self.masses, _ = lattice.triangular_rod(6, 3)
        self.offsets = self.rest - measure.centre_of_mass(self.rest, self.masses)

    def test_a_slide_and_turn_is_no_deformation(self):
        moved = rotate(self.rest, 0.7) + np.array([3.0, -2.0])
        self.assertLess(np.max(np.abs(measure.deformation(self.rest, moved, self.masses))), ROUNDING_TOLERANCE)

    # An even stretch moves each particle outward by its offset times the stretch, whichever way the body has turned.
    def test_a_stretch_is_found_in_the_bodys_own_frame(self):
        moved = rotate(1.01 * self.offsets, 0.7) + np.array([3.0, -2.0])
        found = measure.deformation(self.rest, moved, self.masses)
        self.assertLess(np.max(np.abs(found - 0.01 * self.offsets)), ROUNDING_TOLERANCE)


class AngularMomentumAboutAPoint(unittest.TestCase):
    # A mass of 2 at (3, 1) moving up at 5, about (1, 1): lever arm 2, so L = 2 · 2 · 5 = 20.
    def test_by_hand(self):
        L = measure.angular_momentum_about(np.array([1.0, 1.0]), np.array([[3.0, 1.0]]), np.array([[0.0, 5.0]]),
                                           np.array([2.0]))
        self.assertEqual(L, 20.0)


class TheStretchAndBend(unittest.TestCase):
    def setUp(self):
        self.rest, _, self.bonds = lattice.triangular_rod(12, 6)
        ends = self.rest[self.bonds]
        self.centres = ends.mean(axis=1)
        self.height = self.centres[:, 1] - np.mean(self.rest[:, 1])
        self.slanted = np.abs(ends[:, 1, 1] - ends[:, 0, 1]) > 0.1

    # Only the bonds along the rod are read, so the slanted ones get a strain that would spoil any answer.
    def split(self, strains):
        return measure.stretch_and_bend(self.rest, self.bonds, np.where(self.slanted, 1e3, strains))

    def test_an_even_stretch_is_all_stretching(self):
        _, stretch, curvature = self.split(np.full(len(self.bonds), 0.01))
        self.assertLess(np.max(np.abs(stretch - 0.01)), ROUNDING_TOLERANCE)
        self.assertLess(np.max(np.abs(curvature)), ROUNDING_TOLERANCE)

    # Odd rows sit half a spacing along, so a bend that grows along the rod would leak into the stretch if the rows
    # were compared column by column.
    def test_a_bend_that_grows_along_the_rod_is_all_bending(self):
        x, stretch, curvature = self.split(0.01 * self.centres[:, 0] * self.height)
        self.assertLess(np.max(np.abs(stretch)), ROUNDING_TOLERANCE)
        self.assertLess(np.max(np.abs(curvature - 0.01 * x)), ROUNDING_TOLERANCE)


class TheSettledClock(unittest.TestCase):
    # The clock remembers when the wobble went below the line, and forgets it the moment the wobble rises again.
    def test_it_keeps_the_time_the_wobble_went_below_and_resets_above(self):
        below_since = measure.time_below_line(None, 1.0, 5e-7, 1e-6)
        self.assertEqual(below_since, 1.0)
        self.assertEqual(measure.time_below_line(below_since, 2.0, 3e-7, 1e-6), 1.0)
        self.assertIsNone(measure.time_below_line(below_since, 3.0, 2e-6, 1e-6))
        self.assertIsNone(measure.time_below_line(None, 4.0, 1e-6, 1e-6))


class TheEnergy(unittest.TestCase):
    def total_energy_error(self, dt):
        positions, masses, bonds = lattice.triangular_rod(8, 4)
        rest = forces.rest_lengths(positions, bonds)
        velocities = integrator.impulse(np.zeros_like(positions), masses, 7, np.array([0.0, 0.1]))
        groups = integrator.dashpot_groups(bonds)
        spring = forces.spring_forces(positions, bonds, rest, 1.0)
        no_force = np.zeros_like(positions)
        start = measure.kinetic_energy(velocities, masses)
        largest = 0.0
        for _ in range(round(10.0 / dt)):
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, masses, bonds, rest, 1.0, 0.0, dt, groups, no_force, no_force)
            total = measure.kinetic_energy(velocities, masses) + measure.spring_energy(positions, bonds, rest, 1.0)
            largest = max(largest, abs(total - start))
        return largest / start

    # Without damping the step keeps a nearby energy exactly, so the measured one wobbles by an amount that falls
    # as dt²: halving dt quarters it.
    def test_without_damping_the_energy_error_quarters_when_dt_halves(self):
        ratio = self.total_energy_error(DT) / self.total_energy_error(DT / 2)
        self.assertGreater(ratio, ORDER_RATIO_LOW)
        self.assertLess(ratio, ORDER_RATIO_HIGH)

    # A dashpot kick only removes energy: it slows each bond's stretching, with the positions fixed.
    def test_a_dashpot_kick_never_raises_the_kinetic_energy(self):
        positions, masses, bonds = lattice.triangular_rod(8, 4)
        velocities = np.random.default_rng(SEED).standard_normal(positions.shape)
        for group in integrator.dashpot_groups(bonds):
            kicked = forces.dashpot_kick(positions, velocities, masses, group, 5.0, DT)
            self.assertLess(measure.kinetic_energy(kicked, masses), measure.kinetic_energy(velocities, masses))
            velocities = kicked


if __name__ == "__main__":
    unittest.main()
