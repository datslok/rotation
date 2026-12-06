# Theory

The physics the simulations rest on, as decided. Each decision carries who made it and when; a standing rule is in bold. The full derivation, with sources, is written here in phase 1 of the roadmap. Until then the derivation is the one in the user's brief, [project.md](../project.md), "The derivation the simulations illustrate".

## The claim

With a finite signal speed, starting, stopping or changing an object's rotation requires the object to deform. Steady rotation needs no deformation; changes in rotation do. Rigid rotation is the end state of deformation dying out, not an assumption (the user's brief, Dec 6 2026).

## Decided so far

From the brief (the user's, Dec 6 2026), open to change, since the brief is a start and not a contract:

- **2D, particles joined by central bonds:** springs that push or pull only along the line between two particles.
- **A triangular lattice** for the rod: a square lattice with only central springs has floppy shear modes.
- **Damping is a dashpot on each bond,** a force along the bond proportional to how fast it stretches. **Rule (the user's): never global drag on velocities,** which removes angular momentum and would fake the result.
- **Velocity Verlet,** time step at most about 0.05·√(m/k) for the stiffest spring, checked by halving it.
- **Dimensionless units:** m = 1, spacing a = 1, k = 1 as the base case; one unit of time is √(m/k).
- **The stretch goal** (the relativistic limit) starts only with the user's go, and never as a clamp on the wave speed.
- **Simulation 7 tests the causality argument** with the sound speed v_s in the role of c: the Newtonian twin of a possibly new relativistic bound.
- **Rule (the user's, Dec 6 2026): nothing is presented as a discovery before the sources are read** (the brief's "What's known and what might be new"). Until then, a result is "not found in the sources checked", never "new". Rotation as what deformation settles into is a framing of standard continuum mechanics, not a claim.

## Predictions the simulations test

Each is derived here, then measured; the README reports both, even when they disagree.

| Prediction | Formula | Simulation |
|---|---|---|
| Angular momentum enters at the instant of the push | dL/dt = (rₖ − R) × F | 1, 2 |
| The final spin | ω = J·d / I | 1 to 4 |
| Spin-up time against stiffness | t ≈ size / v_s, slope −1 on log-log axes | 3 |
| The error of τ = Iα against how fast the force changes | ∝ (T / t_force)², slope about 2 | 5 |
| A non-central "copy the force" rule breaks L | L not conserved | 6 |
| The least a body must bend to start turning: a lower bound, not an equality | peak strain ≳ αR² / (2v_s²); the prefactor fitted, not forced to ½ | 7 |
| The fastest spin-up before bonds break | α_max ≈ 2ε_break v_s² / R² | 7 |

## Still open

Each waits for its phase-1 research, then the user's choice:

- **Verlet with dashpots:** a velocity-dependent force makes plain velocity Verlet implicit; how to step it so L stays exact *(from memory: central pair forces keep L in any scheme that applies them in equal and opposite pairs; to check)*.
- **How strong the damping is,** so the wobble dies in a few crossing times without hiding the wave.
- **What "settled" means:** a threshold on the wobble's energy, measurable in every simulation.
- **The triangular lattice's sound speeds,** longitudinal and shear: derived, not guessed.
- **Breaking bonds** (simulation 7) change the model: the breaking strain ε_break, whether a broken bond stays broken, and whether it lives in the shared package or in simulation 7 alone.
- **The minimum-strain argument:** derived properly from the first crossing time R / v_s, and checked against the prior work (Grøn 1979 may hold it).
- **Where the figures live:** committed in `out/`, or chosen ones copied into the docs.
