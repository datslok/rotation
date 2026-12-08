---
paths:
  - "rotation/**"
  - "sims/**"
  - "tests/**"
  - "docs/THEORY.md"
  - "docs/METHOD.md"
  - "docs/SHOWING.md"
  - "README.md"
  - "docs/simulations/**"
---

# Writing the physics

The model is the user's (CLAUDE.md rule 1), recorded in `docs/THEORY.md`, which wins if this list disagrees.

## What keeps the result honest

- **Internal forces are central:** equal, opposite and along the line between the two particles. That is what makes dL/dt equal the outside torque at every instant, mid-wave too.
- **Damping is a dashpot on each bond:** a force along the bond, proportional to how fast it stretches. Never a drag on velocities, a thermostat or a velocity rescale: each of those removes angular momentum and would fake the result.
- **Animations about the speed of sound use the user's switching dashpots** (`switch_on_strain`, the threshold printed on the figure); measurements never do (`docs/SHOWING.md`).
- **Strong dashpots are solved together** (`joint_dashpots=True`): taken in turn at c = 50 they give the wrong settling time. Small pushes only (`docs/research/INTEGRATOR.md`, scheme D).
- **The integrator keeps L to rounding;** a check that it does is a test, not a hope. A smaller time step is checked by halving it.
- **Pushes go in as written:** an impulse adds Δv = J / m to one particle in one step; a force over time is applied over several steps, its shape a named function.
- **Simulation 6 breaks L on purpose;** its rule lives in its own script, never in the shared package, and its test asserts the failure.

## Predictions and results

- **A prediction line comes from its formula,** a result from the simulation; both are labelled, and the legend says which is which.
- **Report what came out,** even when it disagrees with the derivation. Never tune a parameter until a prediction "comes out"; a parameter changes only for a reason written down first.
- **Each number keeps its unit:** time in units of √(m/k), lengths in lattice spacings a, unless the figure says otherwise.
- **Nothing is called new** before the prior work is read (`docs/THEORY.md`, the user's rule): a result not in the sources checked is "not found in the sources checked", in the README too.
- **Measured quantities are measured,** not assumed: the sound speed, the arrival time, the slope of a log-log line (a least-squares fit over a stated range).

## Code that ports to Caracal

- The shared package `rotation/` holds the physics: building lattices, forces, the integrator, centre of mass, L, I, the best-fit slide and turn, the energy split. Each simulation is a short script in `sims/` that uses it, numbered from 01 (the dumbbell) to 07 (the minimum strain).
- Pure functions on arrays: positions and velocities `(N, 2)` float64, masses `(N,)`, bonds `(B, 2)` integer index pairs. No hidden state; parameters passed in, or named constants at the top of a script.
- In 2D, the cross product of two vectors is the scalar `x1 * y2 - y1 * x2`; one helper computes it, used everywhere.
- Every run writes its numbers to CSV in `out/<simulation>/`, one column per quantity with its name and unit in the header, so a Caracal run can be compared value by value. `out/` is git-ignored; the figures the README and the simulations' pages show are also written to docs/figures/ and every `.mp4` to docs/videos/, refreshed by each run (`docs/SHOWING.md`).
