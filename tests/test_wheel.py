"""The wheel of simulation 7 (docs/SHOWING.md): cut from the triangular lattice, pushed evenly round its rim, and how
much a slow spin-up strains it.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_wheel.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import integrator, lattice, measure, modes, predict, runs  # noqa: E402
from rotation.vectors import cross, rotate, sideways  # noqa: E402

RADIUS = 5.0
K = 1.0
SIXTH_TURN = np.pi / 3.0
# Sums of about a hundred numbers of size 1 to 5, each rounded once.
ROUNDING_TOLERANCE = 1e-12
# The smooth disc's formula leaves the lattice out, which matters less the bigger the wheel: about a spacing in R.
SMOOTH_DISC_RADIUS = 12.0
SMOOTH_DISC_TOLERANCE = 1.0 / SMOOTH_DISC_RADIUS

# The slow spin-up. A spinning wheel also stretches, by about (ωR)², against the αR² / 3 measured here: with α = 1e-10
# reached by t = 100 and held to t = 150, ωR is 5e-8 and that is about 3e-6 of it. What the rise leaves wobbling dies
# at the rate c ω² / 2, so by exp(-10) or more over the hold.
ALPHA = 1e-10
RISE = 100.0
HOLD = 50.0
DAMPING = 2.0
SLOW_TOLERANCE = 1e-4


# Whether two sets of points are the same, in any order.
def same_points(a, b):
    nearest = np.min(np.linalg.norm(a[:, None] - b[None], axis=2), axis=1)
    return len(a) == len(b) and np.max(nearest) < ROUNDING_TOLERANCE


class TheWheel(unittest.TestCase):
    def setUp(self):
        self.positions, self.masses, self.bonds = lattice.triangular_wheel(RADIUS)

    def test_arrays_are_fixed_size_float64_and_integer_bonds(self):
        self.assertEqual((self.positions.dtype, self.masses.dtype, self.bonds.dtype),
                         (np.float64, np.float64, np.int64))
        self.assertEqual(self.masses.tolist(), [1.0] * len(self.positions))

    # Radius 1 by hand: a particle and its six neighbours, joined by six spokes and six sides.
    def test_the_smallest_wheel_is_a_hexagon_with_its_centre(self):
        positions, _, bonds = lattice.triangular_wheel(1.0)
        self.assertEqual((len(positions), len(bonds)), (7, 12))

    # Every lattice point within the radius, counted on a lattice built another way: a big rod's, about one particle.
    def test_it_holds_every_lattice_point_within_the_radius(self):
        rod, _, _ = lattice.triangular_rod(20, 21)
        from_centre = rod - rod[10 * 20 + 10]
        inside = from_centre[np.linalg.norm(from_centre, axis=1) <= RADIUS + ROUNDING_TOLERANCE]
        self.assertTrue(same_points(self.positions, inside))

    def test_the_bonds_are_exactly_the_pairs_one_spacing_apart_in_order(self):
        distances = np.linalg.norm(self.positions[:, None] - self.positions[None], axis=2)
        first, second = np.nonzero(np.triu(np.abs(distances - 1.0) < 1e-6))
        pairs = [tuple(bond) for bond in self.bonds.tolist()]
        self.assertEqual(sorted(pairs), list(zip(first.tolist(), second.tolist())))
        self.assertEqual([i for i, _ in pairs], sorted(i for i, _ in pairs))

    def test_it_looks_the_same_after_a_sixth_of_a_turn(self):
        self.assertTrue(same_points(self.positions, rotate(self.positions, SIXTH_TURN)))

    # It moves freely only as a rigid body: no floppy particle on its jagged rim.
    def test_it_has_exactly_the_three_rigid_zero_modes(self):
        squared = np.linalg.eigvalsh(modes.stiffness_matrix(self.positions, self.bonds, K))
        self.assertEqual(np.sum(squared < 1e-9), modes.RIGID_MOTIONS)


class TheRimsPush(unittest.TestCase):
    TORQUE = 0.7

    def setUp(self):
        self.positions, self.masses, self.bonds = lattice.triangular_wheel(RADIUS)
        self.rim = lattice.edge_particles(len(self.positions), self.bonds)
        self.push = integrator.rim_push(self.positions, self.masses, self.rim, self.TORQUE)

    # Two sizes: the rim of radius 5 happens to have no particle with exactly 5 neighbours, that of radius 12 has.
    def test_the_rim_is_what_has_fewer_than_six_neighbours(self):
        for radius in (RADIUS, SMOOTH_DISC_RADIUS):
            positions, _, bonds = lattice.triangular_wheel(radius)
            distances = np.linalg.norm(positions[:, None] - positions[None], axis=2)
            neighbours = np.sum(np.abs(distances - 1.0) < 1e-6, axis=1)
            rim = lattice.edge_particles(len(positions), bonds)
            self.assertEqual(rim.tolist(), np.flatnonzero(neighbours < 6).tolist())

    def test_equal_forces_along_the_rim_and_none_inside(self):
        sizes = np.linalg.norm(self.push, axis=1)
        self.assertLess(np.ptp(sizes[self.rim]), ROUNDING_TOLERANCE)
        self.assertEqual(np.count_nonzero(sizes), len(self.rim))
        self.assertLess(np.max(np.abs(np.sum(self.push * self.positions, axis=1))), ROUNDING_TOLERANCE)

    # Turned with the wheel, as simulation 7 turns it, and with the wheel somewhere else.
    def test_no_net_force_and_the_torque_asked_for_also_once_turned(self):
        for angle in (0.0, 0.4, 2.0):
            turned = rotate(self.positions, angle) + np.array([3.0, -2.0])
            offsets = turned - measure.centre_of_mass(turned, self.masses)
            for push in (rotate(self.push, angle), integrator.rim_push(turned, self.masses, self.rim, self.TORQUE)):
                self.assertLess(np.max(np.abs(np.sum(push, axis=0))), ROUNDING_TOLERANCE)
                self.assertLess(abs(np.sum(cross(offsets, push)) - self.TORQUE), ROUNDING_TOLERANCE)


class TheSlowSpinUp(unittest.TestCase):
    def wheel_and_push(self, radius, alpha):
        positions, masses, bonds = lattice.triangular_wheel(radius)
        rim = lattice.edge_particles(len(positions), bonds)
        torque = alpha * measure.moment_of_inertia(positions, masses)
        return positions, masses, bonds, integrator.rim_push(positions, masses, rim, torque)

    # Newton's second law on every particle: the springs and the push together give it α × its offset.
    def test_the_springs_and_the_push_turn_every_particle_together(self):
        positions, masses, bonds, push = self.wheel_and_push(RADIUS, 1.0)
        strains = predict.slow_spin_up_strains(positions, masses, bonds, push, K)
        along = positions[bonds[:, 1]] - positions[bonds[:, 0]]
        total = push.copy()
        np.add.at(total, bonds[:, 0], K * strains[:, None] * along)
        np.add.at(total, bonds[:, 1], -K * strains[:, None] * along)
        self.assertLess(np.max(np.abs(total - sideways(positions))), 1e-10)

    # Pushed everywhere in proportion to its mass and its distance from the centre, a body turns with no strain at all.
    # Unequal masses, as with equal ones the solver would hide a wrong share.
    def test_a_torque_on_every_particle_strains_nothing(self):
        positions, _, bonds, _ = self.wheel_and_push(RADIUS, 1.0)
        masses = 1.0 + np.arange(len(positions)) % 3
        push = masses[:, None] * sideways(positions - measure.centre_of_mass(positions, masses))
        self.assertLess(np.max(np.abs(predict.slow_spin_up_strains(positions, masses, bonds, push, K))), 1e-10)

    # The smooth disc's αR² / 8v_T², with v_T² = 3k / 8m (docs/research/MINIMUM_STRAIN.md, route C).
    def test_a_large_wheel_comes_close_to_the_smooth_disc(self):
        positions, masses, bonds, push = self.wheel_and_push(SMOOTH_DISC_RADIUS, 1.0)
        largest = np.max(predict.slow_spin_up_strains(positions, masses, bonds, push, K))
        smooth = predict.smooth_disc_strain(1.0, SMOOTH_DISC_RADIUS, K)
        self.assertLess(abs(smooth - SMOOTH_DISC_RADIUS ** 2 / 3.0), ROUNDING_TOLERANCE * smooth)
        self.assertLess(abs(largest / smooth - 1.0), SMOOTH_DISC_TOLERANCE)

    # The simulation itself, every bond: a push that grows slowly and then stays, on a wheel free to wobble.
    def test_a_simulated_slow_push_strains_every_bond_as_predicted(self):
        positions, masses, bonds, push = self.wheel_and_push(RADIUS, ALPHA)
        result = runs.run_frames(positions, np.zeros_like(positions), masses, bonds, K, DAMPING, 0.05, RISE + HOLD,
                                 RISE + HOLD, "slow spin-up",
                                 outside_force=lambda t: push * np.sin(np.pi / 2 * min(t / RISE, 1.0)) ** 2)
        predicted = predict.slow_spin_up_strains(positions, masses, bonds, push, K)
        self.assertLess(np.max(np.abs(result["strains"][-1] - predicted)) / np.max(predicted), SLOW_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
