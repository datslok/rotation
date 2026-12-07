"""The predictions the simulations draw beside their results (docs/THEORY.md, "Predictions the simulations test"):
the spin an impulse gives, J·d / I; the dumbbell's settled, stretched shape and its ω; and the force the dumbbell's
far mass feels just after the push.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_predict.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, predict  # noqa: E402

K = 1.0
# Newton's method finds the length to a few roundings of it. The stretch ℓ − ℓ₀ is a small difference, so the
# force balance is checked against k ℓ, the force a rounding of ℓ would be worth, not against the stretch itself.
BALANCE_ROUNDINGS = 8.0
EPS = np.finfo(float).eps
# L = μ ℓ² ω has no difference in it, so it holds to a few roundings directly.
L_TOLERANCE = 1e-14
# A gentle spin stretches by a strain of about 2e-8 here; the next term is about 3 times that strain, relatively.
SMALL_SPIN_TOLERANCE = 1e-6
# The early force law drops terms of order c·t (the dashpot slowing the stretch) and k·t² (the far mass moving),
# under 1 % up to t = 0.05 at c = 0.1 (docs/THEORY.md).
EARLY_TOLERANCE = 1e-2


def relative_difference(a, b):
    return abs(a - b) / abs(b)


class TheImpulsesSpin(unittest.TestCase):
    def test_a_dumbbell_pushed_on_one_end_spins_at_J_over_its_length(self):
        # Lever arm half the length, I = 2 m (ℓ/2)², so ω = J·(ℓ/2) / (ℓ²/2) = J / ℓ, clockwise for an upward push
        # on the left mass.
        positions, masses, bonds = lattice.dumbbell(2.0)
        lever = positions[0] - measure.centre_of_mass(positions, masses)
        I = measure.moment_of_inertia(positions, masses)
        self.assertEqual(predict.omega_from_impulse(lever, np.array([0.0, 0.1]), I), -0.05)

    def test_it_is_L_over_I_right_after_the_push(self):
        positions, masses, bonds = lattice.triangular_rod(5, 3)
        J = np.array([0.03, 0.1])
        velocities = integrator.impulse(np.zeros_like(positions), masses, 4, J)
        lever = positions[4] - measure.centre_of_mass(positions, masses)
        I = measure.moment_of_inertia(positions, masses)
        L = measure.angular_momentum(positions, velocities, masses)
        self.assertLess(relative_difference(predict.omega_from_impulse(lever, J, I), L / I), 1e-15)


class NewtonsRigidBody(unittest.TestCase):
    # A rod pushed on a corner, moved as Newton's rigid body would: sliding at J / M, turning at J·d / I at once.
    def setUp(self):
        self.rest, self.masses, _ = lattice.triangular_rod(8, 3)
        self.J = np.array([0.0, 0.1])
        self.centre = measure.centre_of_mass(self.rest, self.masses)
        self.omega = predict.omega_from_impulse(self.rest[0] - self.centre, self.J,
                                                measure.moment_of_inertia(self.rest, self.masses))

    def test_it_starts_at_rest_shape(self):
        moved = predict.rigid_body_after_impulse(self.rest, self.masses, 0, self.J, 0.0)
        self.assertLess(np.max(np.abs(moved - self.rest)), 1e-15)

    def test_it_slides_at_J_over_M_and_turns_at_J_d_over_I(self):
        t = 7.0
        moved = predict.rigid_body_after_impulse(self.rest, self.masses, 0, self.J, t)
        shift, angle = measure.best_fit_turn(self.rest, moved, self.masses)
        self.assertLess(np.max(np.abs(shift - self.J / np.sum(self.masses) * t)), 1e-13)
        self.assertLess(abs(angle - self.omega * t), 1e-13)

    def test_it_keeps_every_distance(self):
        moved = predict.rigid_body_after_impulse(self.rest, self.masses, 0, self.J, 30.0)
        bonds = lattice.triangular_rod(8, 3)[2]
        self.assertLess(np.max(np.abs(forces.bond_lengths(moved, bonds) - 1.0)), 1e-13)


class ARigidBodysSteadySpin(unittest.TestCase):
    # The linear solve goes through the rod's softest bending mode, so it loses a few digits to rounding.
    SOLVE_TOLERANCE = 1e-9

    def test_a_dumbbells_bond_pulls_each_mass_round_its_circle(self):
        # Each unit mass circles at half the length: m ω² ℓ / 2 = 0.3² · 2 / 2.
        positions, masses, bonds = lattice.dumbbell(2.0)
        tension = predict.steady_spin_forces(positions, masses, bonds, 0.3, K)
        self.assertLess(abs(tension[0] - 0.09), self.SOLVE_TOLERANCE)

    def test_the_bonds_pull_every_particle_towards_the_centre(self):
        # Unequal masses, so offsets taken from anywhere but the centre of mass don't balance.
        positions, masses, bonds = lattice.triangular_rod(8, 3)
        masses = masses + np.arange(len(masses)) / len(masses)
        omega = 0.01
        tension = predict.steady_spin_forces(positions, masses, bonds, omega, K)
        along = positions[bonds[:, 1]] - positions[bonds[:, 0]]
        along /= np.linalg.norm(along, axis=1)[:, None]
        pull = np.zeros_like(positions)
        np.add.at(pull, bonds[:, 0], tension[:, None] * along)
        np.add.at(pull, bonds[:, 1], -tension[:, None] * along)
        needed = -omega ** 2 * masses[:, None] * (positions - measure.centre_of_mass(positions, masses))
        self.assertLess(np.max(np.abs(pull - needed)) / np.max(np.abs(needed)), self.SOLVE_TOLERANCE)

    def test_the_forces_are_the_same_at_any_stiffness(self):
        # What makes them the rigid limit's: the stretch falls as 1 / k, the force stays.
        positions, masses, bonds = lattice.triangular_rod(8, 3)
        soft = predict.steady_spin_forces(positions, masses, bonds, 0.01, 1.0)
        stiff = predict.steady_spin_forces(positions, masses, bonds, 0.01, 1e4)
        self.assertLess(np.max(np.abs(stiff - soft)) / np.max(np.abs(soft)), self.SOLVE_TOLERANCE)


class TheDumbbellSettles(unittest.TestCase):
    def check_balance(self, L, masses, rest):
        length = predict.dumbbell_settled_length(L, masses, K, rest)
        omega = predict.dumbbell_settled_omega(L, masses, K, rest)
        mu = masses[0] * masses[1] / (masses[0] + masses[1])
        # The spring's pull is what holds each mass on its circle, and the spin still carries all of L.
        self.assertGreater(length, rest)
        self.assertLess(abs(K * (length - rest) - mu * omega ** 2 * length), BALANCE_ROUNDINGS * EPS * K * length)
        self.assertLess(relative_difference(mu * length ** 2 * omega, L), L_TOLERANCE)

    def test_the_settled_spring_holds_the_masses_on_their_circle(self):
        self.check_balance(0.05, np.array([1.0, 1.0]), 1.0)

    def test_it_balances_for_unequal_masses_and_a_hard_spin(self):
        self.check_balance(0.7, np.array([1.0, 3.0]), 2.0)

    def test_a_gentle_spin_stretches_by_L_squared_over_mu_k_rest_cubed(self):
        # To first order, k (ℓ − ℓ₀) = L² / (μ ℓ₀³).
        L, masses, rest = 1e-4, np.array([1.0, 1.0]), 1.0
        stretch = predict.dumbbell_settled_length(L, masses, K, rest) - rest
        self.assertLess(relative_difference(stretch, L ** 2 / (0.5 * K * rest ** 3)), SMALL_SPIN_TOLERANCE)

    def test_the_settled_spin_is_below_the_rest_shapes(self):
        # The brief's J·d / I uses the shape at rest; stretched, I is larger, so ω is smaller.
        L, masses, rest = 0.05, np.array([1.0, 1.0]), 1.0
        self.assertLess(predict.dumbbell_settled_omega(L, masses, K, rest), L / (0.5 * rest ** 2))


class TheFarMassAtFirst(unittest.TestCase):
    # A dumbbell pushed up on its left mass, stepped as simulation 1 steps it, with the far mass's spring force read
    # at each step.
    def far_forces(self, J, c, dt, n_steps):
        positions, masses, bonds = lattice.dumbbell(1.0)
        rest = forces.rest_lengths(positions, bonds)
        velocities = integrator.impulse(np.zeros_like(positions), masses, 0, np.array([0.0, J]))
        groups = integrator.dashpot_groups(bonds)
        spring = forces.spring_forces(positions, bonds, rest, K)
        no_force = np.zeros_like(positions)
        far = [spring[1].copy()]
        for _ in range(n_steps):
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, masses, bonds, rest, K, c, dt, groups, no_force, no_force)
            far.append(spring[1].copy())
        return far

    def test_no_force_at_all_at_the_instant_of_the_push(self):
        far = self.far_forces(0.1, 0.1, 0.01, 0)
        self.assertEqual(far[0][0], 0.0)
        self.assertEqual(far[0][1], 0.0)

    def test_it_grows_as_t_squared_along_and_t_cubed_sideways(self):
        J, dt = 0.1, 0.01
        far = self.far_forces(J, 0.1, dt, 5)
        for n in range(1, 6):
            along, sideways = predict.dumbbell_far_force_early(J, 1.0, K, 1.0, n * dt)
            # The far mass is pulled back towards the pushed one (−x) and up with it (+y).
            self.assertLess(relative_difference(-far[n][0], along), EARLY_TOLERANCE)
            self.assertLess(relative_difference(far[n][1], sideways), EARLY_TOLERANCE)



class TheRigidBodysVelocities(unittest.TestCase):
    # The one motion that keeps the push's P and L and stretches no bond.
    def test_they_carry_the_pushes_P_and_L_and_stretch_nothing(self):
        rest, masses, bonds = lattice.triangular_rod(8, 3)
        J = np.array([0.02, 0.1])
        velocities = predict.rigid_velocities_after_impulse(rest, masses, 0, J)
        J_d = predict.omega_from_impulse(rest[0] - measure.centre_of_mass(rest, masses), J, 1.0)
        self.assertLess(np.max(np.abs(measure.momentum(velocities, masses) - J)), 1e-12)
        self.assertLess(abs(measure.angular_momentum(rest, velocities, masses) - J_d), 1e-12)
        along = rest[bonds[:, 1]] - rest[bonds[:, 0]]
        stretching = np.sum(along * (velocities[bonds[:, 1]] - velocities[bonds[:, 0]]), axis=1)
        self.assertLess(np.max(np.abs(stretching)), 1e-12)


if __name__ == "__main__":
    unittest.main()
