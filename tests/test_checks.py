"""The brief's checks on a settled body ("Checks" in project.md), as the user chose to read them (docs/THEORY.md):
the far end's ω within 0.1 % of J·d / I once settled, and the whole body's ω barely changed by halving dt.

The other checks live with the code they test: P and L kept, L = J·d, and the rigid spin in tests/test_integrator.py.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_checks.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, modes, predict  # noqa: E402

# The brief's numbers.
FINAL_OMEGA_TOLERANCE = 1e-3
HALVED_STEP_TOLERANCE = 1e-6

# A small rod, pushed sideways on its first corner; its far end is the last 2 columns, about as long as it is thick.
N_ALONG = 8
N_ACROSS = 4
FAR_COLUMNS = 2
PUSH = np.array([0.0, 0.1])
K = 1.0
C = 50.0  # strong, where only the settled state counts (docs/THEORY.md)
DT = 0.05

# The rod settles at t ≈ 165 with this step, 225 with the dashpots solved together (docs/research/INTEGRATOR.md);
# where it settles is the same. A run still wobbling at 400 has lost its damping.
LONGEST_SETTLE = 400.0
# For the halved step, a fixed time past settling, so both runs are compared at the same moment.
COMPARE_AT = 200.0
# How often the wobble energy is checked: the split costs a little, and a few steps late doesn't matter.
CHECK_EVERY = 20


def pushed_rod():
    positions, masses, bonds = lattice.triangular_rod(N_ALONG, N_ACROSS)
    rest = forces.rest_lengths(positions, bonds)
    velocities = integrator.impulse(np.zeros_like(positions), masses, 0, PUSH)
    return positions, velocities, masses, bonds, rest


def predicted_omega(positions, masses):
    lever = positions[0] - measure.centre_of_mass(positions, masses)
    return predict.omega_from_impulse(lever, PUSH, measure.moment_of_inertia(positions, masses))


# Steps until settled: the wobble energy below measure.SETTLED_FRACTION of what the push put in, and staying below
# for half the slowest wobble's period. Returns the state and the time, or None if still wobbling at LONGEST_SETTLE.
def run_until_settled(positions, velocities, masses, bonds, rest):
    line = measure.SETTLED_FRACTION * measure.kinetic_energy(velocities, masses)
    wait = modes.slowest_wobble_period(positions, masses, bonds, K) / 2.0
    groups = integrator.dashpot_groups(bonds)
    spring = forces.spring_forces(positions, bonds, rest, K)
    no_force = np.zeros_like(positions)
    below_since = None
    for n in range(1, round(LONGEST_SETTLE / DT) + 1):
        positions, velocities, spring = integrator.step(
            positions, velocities, spring, masses, bonds, rest, K, C, DT, groups, no_force, no_force)
        if n % CHECK_EVERY == 0:
            t = n * DT
            below_since = measure.time_below_line(below_since, t, measure.wobble_energy(positions, velocities, masses),
                                                  line)
            if below_since is not None and t - below_since >= wait:
                return positions, velocities, t
    return None


def whole_body_omega_at(dt):
    positions, velocities, masses, bonds, rest = pushed_rod()
    groups = integrator.dashpot_groups(bonds)
    spring = forces.spring_forces(positions, bonds, rest, K)
    no_force = np.zeros_like(positions)
    for _ in range(round(COMPARE_AT / dt)):
        positions, velocities, spring = integrator.step(
            positions, velocities, spring, masses, bonds, rest, K, C, dt, groups, no_force, no_force)
    return measure.rigid_fit(positions, velocities, masses)[1]


class TheSettledBody(unittest.TestCase):
    def test_once_settled_the_far_end_turns_at_J_d_over_I(self):
        positions, velocities, masses, bonds, rest = pushed_rod()
        predicted = predicted_omega(positions, masses)
        settled = run_until_settled(positions, velocities, masses, bonds, rest)
        self.assertIsNotNone(settled, f"still wobbling at t = {LONGEST_SETTLE}")
        positions, velocities, _ = settled
        far = lattice.last_columns(N_ALONG, N_ACROSS, FAR_COLUMNS)
        _, far_omega = measure.rigid_fit(positions[far], velocities[far], masses[far])
        self.assertLess(abs(far_omega - predicted) / abs(predicted), FINAL_OMEGA_TOLERANCE)

    def test_halving_the_time_step_barely_changes_the_final_omega(self):
        coarse = whole_body_omega_at(DT)
        fine = whole_body_omega_at(DT / 2)
        self.assertLess(abs(coarse - fine) / abs(fine), HALVED_STEP_TOLERANCE)


if __name__ == "__main__":
    unittest.main()
