"""Tests of rotation/integrator.py: the bond groups, the push, and the step (the brief's checks the step alone answers).

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_integrator.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice  # noqa: E402
from rotation.vectors import cross  # noqa: E402
from tests.helpers import (angular_momentum, angular_momentum_about_centre, centre_of_mass,  # noqa: E402
                           momentum)

# The brief's tolerance for P and L, relative ("Checks" in project.md).
CONSERVATION_TOLERANCE = 1e-10

# A rounding-level check of a few hundred terms of size about 1.
ROUNDING_TOLERANCE = 1e-12

# Second order: halving dt quarters the error. The window allows for the error's next term at these step sizes.
ORDER_RATIO_LOW = 3.5
ORDER_RATIO_HIGH = 4.5

# A sudden start overshoots the steady stretch at most twice (docs/THEORY.md, "Rigid stays rigid").
OVERSHOOT = 2.0

# The strain at ω and at ω/2 should differ by exactly 4 in the linear limit; a few % allows for the next order.
SPIN_RATIO_TOLERANCE = 0.05

K = 1.0
DT = 0.05

# A sideways push on the bottom row's far corner of the 8 × 4 rod: off the centre, and off the origin, where
# particle 0 sits and the angular momentum about the origin would start at 0.
PUSHED = 7
PUSH = np.array([0.0, 0.1])


def rod_at_rest(n_along=8, n_across=4):
    positions, masses, bonds = lattice.triangular_rod(n_along, n_across)
    return positions, np.zeros_like(positions), masses, bonds, forces.rest_lengths(positions, bonds)


# Steps a body with no outside force, as the simulations will once a push is over.
def run(positions, velocities, masses, bonds, rest, c, dt, n_steps, watch=None):
    groups = integrator.dashpot_groups(bonds)
    spring = forces.spring_forces(positions, bonds, rest, K)
    no_force = np.zeros_like(positions)
    for _ in range(n_steps):
        positions, velocities, spring = integrator.step(
            positions, velocities, spring, masses, bonds, rest, K, c, dt, groups, no_force, no_force)
        if watch is not None:
            watch(positions, velocities)
    return positions, velocities


class TheBondGroups(unittest.TestCase):
    def test_every_bond_is_in_exactly_one_group_and_no_group_shares_a_particle(self):
        _, _, bonds = lattice.triangular_rod(40, 6)
        groups = integrator.dashpot_groups(bonds)
        listed = np.concatenate(groups)
        self.assertEqual(sorted(map(tuple, listed.tolist())), sorted(map(tuple, bonds.tolist())))
        for group in groups:
            self.assertEqual(len(np.unique(group)), group.size)

    # Inside the rod each particle has 6 bonds, so 6 groups is the fewest possible; docs/research/INTEGRATOR.md.
    def test_the_rod_needs_six_groups_and_the_dumbbell_one(self):
        self.assertEqual(len(integrator.dashpot_groups(lattice.triangular_rod(40, 6)[2])), 6)
        self.assertEqual(len(integrator.dashpot_groups(lattice.dumbbell(1.0)[2])), 1)

    def test_groups_keep_the_bonds_listed_order(self):
        _, _, bonds = lattice.triangular_rod(8, 4)
        order = {tuple(bond): index for index, bond in enumerate(bonds.tolist())}
        for group in integrator.dashpot_groups(bonds):
            indices = [order[tuple(bond)] for bond in group.tolist()]
            self.assertEqual(indices, sorted(indices))


class ThePush(unittest.TestCase):
    def test_an_impulse_adds_J_over_m_to_one_particle_only(self):
        _, velocities, masses, _, _ = rod_at_rest()
        masses = masses.copy()
        masses[5] = 2.0
        pushed = integrator.impulse(velocities, masses, 5, np.array([0.0, 3.0]))
        self.assertEqual(pushed[5].tolist(), [0.0, 1.5])
        pushed[5] = 0.0
        self.assertFalse(np.any(pushed))
        self.assertFalse(np.any(velocities))

    # Before any bond has carried it on, the push's angular momentum about the centre of mass is d × J.
    def test_right_after_the_push_L_is_the_lever_arm_cross_J(self):
        positions, velocities, masses, _, _ = rod_at_rest()
        J = np.array([0.0, 0.1])
        pushed = integrator.impulse(velocities, masses, 0, J)
        expected = cross(positions[0] - centre_of_mass(positions, masses), J)
        L = angular_momentum_about_centre(positions, pushed, masses)
        self.assertLess(abs(L - expected) / abs(expected), CONSERVATION_TOLERANCE)

    # The step averages the outside force at its two ends, which is exact for a force growing in a straight line:
    # P(t) = ∫ F dt = a t² / 2. The springs add nothing to P.
    def test_a_force_growing_steadily_gives_the_momentum_of_its_integral(self):
        positions, velocities, masses, bonds, rest = rod_at_rest()
        groups = integrator.dashpot_groups(bonds)
        spring = forces.spring_forces(positions, bonds, rest, K)
        a = np.array([0.02, -0.01])
        n_steps = 200
        for n in range(n_steps):
            outside_now = np.zeros_like(positions)
            outside_next = np.zeros_like(positions)
            outside_now[3] = a * n * DT
            outside_next[3] = a * (n + 1) * DT
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, masses, bonds, rest, K, 5.0, DT, groups, outside_now, outside_next)
        expected = a * (n_steps * DT) ** 2 / 2.0
        error = np.max(np.abs(momentum(velocities, masses) - expected)) / np.max(np.abs(expected))
        self.assertLess(error, ROUNDING_TOLERANCE)


class TheStep(unittest.TestCase):
    def test_a_step_changes_nothing_it_is_given(self):
        positions, velocities, masses, bonds, rest = rod_at_rest()
        velocities = integrator.impulse(velocities, masses, PUSHED, PUSH)
        spring = forces.spring_forces(positions, bonds, rest, K)
        copies = [array.copy() for array in (positions, velocities, spring)]
        no_force = np.zeros_like(positions)
        integrator.step(positions, velocities, spring, masses, bonds, rest, K, 5.0, DT,
                        integrator.dashpot_groups(bonds), no_force, no_force)
        for array, copy in zip((positions, velocities, spring), copies):
            self.assertTrue(np.array_equal(array, copy))

    # With no spring, a dumbbell pulled apart along its bond feels only its dashpot, whose two half steps together
    # slow the stretching by exactly exp(−c (1/m₁ + 1/m₂) dt) each step.
    def test_a_step_damps_the_stretching_by_exactly_the_dashpots_factor(self):
        positions, masses, bonds = lattice.dumbbell(1.0)
        rest = forces.rest_lengths(positions, bonds)
        velocities = np.array([[-0.5, 0.0], [0.5, 0.0]])
        c, n_steps = 2.0, 10
        groups = integrator.dashpot_groups(bonds)
        no_force = np.zeros_like(positions)
        spring = np.zeros_like(positions)
        for _ in range(n_steps):
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, masses, bonds, rest, 0.0, c, DT, groups, no_force, no_force)
        expected = 1.0 * np.exp(-c * 2.0 * DT * n_steps)
        self.assertLess(abs((velocities[1, 0] - velocities[0, 0]) - expected), ROUNDING_TOLERANCE)

    # The brief's first check: P and L kept to 1e-10 between pushes, with damping on, weak and strong.
    def test_momentum_and_angular_momentum_are_kept_through_a_push(self):
        for c in (0.5, 50.0):
            positions, velocities, masses, bonds, rest = rod_at_rest()
            velocities = integrator.impulse(velocities, masses, PUSHED, PUSH)
            P_start = momentum(velocities, masses)
            L_start = angular_momentum(positions, velocities, masses)
            positions, velocities = run(positions, velocities, masses, bonds, rest, c, DT, 400)
            P_error = np.max(np.abs(momentum(velocities, masses) - P_start)) / np.max(np.abs(P_start))
            L_error = abs(angular_momentum(positions, velocities, masses) - L_start) / abs(L_start)
            self.assertLess(P_error, CONSERVATION_TOLERANCE, c)
            self.assertLess(L_error, CONSERVATION_TOLERANCE, c)

    # Second order: the gap between dt and dt/2 is 4 times the gap between dt/2 and dt/4. Only once c·dt is small:
    # at c = 50 the ratio climbs 2.2, 3.2, 3.7, 3.9 as dt halves from 0.05 (docs/research/INTEGRATOR.md), so the
    # check runs at weak and middling damping.
    def test_halving_the_time_step_quarters_the_error(self):
        for c in (0.5, 5.0):
            ends = []
            for dt in (DT, DT / 2, DT / 4):
                positions, velocities, masses, bonds, rest = rod_at_rest()
                velocities = integrator.impulse(velocities, masses, PUSHED, PUSH)
                end, _ = run(positions, velocities, masses, bonds, rest, c, dt, round(10.0 / dt))
                ends.append(end)
            ratio = np.max(np.abs(ends[0] - ends[1])) / np.max(np.abs(ends[1] - ends[2]))
            self.assertGreater(ratio, ORDER_RATIO_LOW, c)
            self.assertLess(ratio, ORDER_RATIO_HIGH, c)


# "Rigid stays rigid," as the user chose to read it (docs/THEORY.md): a spinning rod must stretch to keep its
# particles on their circles, so its strain grows as ω² and stays under twice the steady stretch at the middle.
# That stretch, for rows of N particles: the middle bonds pull in the far half, each particle ω² x from the centre
# at x = ½, 3/2, … (N − 1)/2, which adds to ω² N²/8 per row. Each row carries mass 1 per unit length and stretches
# at the bar speed 1 (docs/THEORY.md), so the strain there is ω² N²/8: a bar of length L = N a, each particle
# holding one spacing.
class TheRigidSpin(unittest.TestCase):
    N_ALONG = 20
    OMEGA = 0.01
    # A few periods of the rod's slowest stretching wobble, 2L / v_bar ≈ 40 with v_bar = 1 (docs/THEORY.md).
    DURATION = 120.0

    def largest_strain(self, omega):
        positions, _, masses, bonds, rest = rod_at_rest(self.N_ALONG, 4)
        offsets = positions - centre_of_mass(positions, masses)
        velocities = omega * np.column_stack((-offsets[:, 1], offsets[:, 0]))
        largest = [0.0]

        def watch(positions, _):
            largest[0] = max(largest[0], np.max(np.abs(forces.bond_strain(positions, bonds, rest))))

        run(positions, velocities, masses, bonds, rest, 0.5, DT, round(self.DURATION / DT), watch)
        return largest[0]

    def test_the_strain_grows_as_omega_squared_and_stays_under_the_overshoot(self):
        strain = self.largest_strain(self.OMEGA)
        half_spin_strain = self.largest_strain(self.OMEGA / 2)
        estimate = self.OMEGA ** 2 * self.N_ALONG ** 2 / 8.0
        self.assertLess(abs(strain / half_spin_strain - 4.0) / 4.0, SPIN_RATIO_TOLERANCE)
        self.assertLess(strain, OVERSHOOT * estimate)


if __name__ == "__main__":
    unittest.main()
