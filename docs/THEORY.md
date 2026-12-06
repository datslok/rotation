# Theory

The physics the simulations rest on, as decided. Each decision carries who made it and when; a standing rule is in bold. The full derivation, with sources, is written here in phase 1 of the roadmap. Until then the derivation is the one in the user's brief, [project.md](../project.md), "The derivation the simulations illustrate".

## The claim

With a finite signal speed, starting, stopping or changing an object's rotation requires the object to deform. Steady rotation needs no deformation; changes in rotation do. Rigid rotation is the end state of deformation dying out, not an assumption (the user's brief, Dec 6 2026).

## Prior work

What the sources say, read Dec 6 2026: [research/PRIOR_WORK.md](research/PRIOR_WORK.md).

- **Known:** a Born-rigid body can't be set rotating (Herglotz and Noether, 1910); the strain this forces is computed only for programs imposed from outside, and depends on the final rim speed, not on α (Grøn 1979: "independent of the angular acceleration").
- **The straight-line twin is known:** a pushed body stays near-rigid only for a well below c² / 2R (Medina 2006, by the same crossing-time argument); a Born-rigid rod's front below c² / L.
- **The Newtonian twin's scaling is known:** angular acceleration strains a disc by about αR² / v_s² quasi-statically (Reid 1972, "acceleration stresses"); simulation 7 measures the prefactor.
- **Not found in the sources checked:** the strain bound αR² / 2c² for every material, and α_max ≈ c² / R². The elastic treatments (Cavalleri 1968, McCrea 1971, Dewan & Beran 1959) solve steady rotation or assume the acceleration away; McCrea: setting a body in motion "cannot be investigated here".
- **The swap of v_s for c rests on causality:** no signal outruns light, a requirement on every viable model of matter (Ellis et al. 2007), and the argument needs only the first signal. Trachenko et al.'s 36 km/s is an order-of-magnitude scale for ordinary solids and liquids, not a law; real sound peaks at about 18 km/s, in diamond ([research/SOUND_SPEED.md](research/SOUND_SPEED.md)).

## The lattice, derived

From [research/LATTICE.md](research/LATTICE.md), Dec 6 2026, in units of a√(k/m):

- **Rigid:** about 3 springs per particle against the 2 needed; a finite strip is rigid as it can be built one particle at a time, each tied by two springs not in line with it.
- **Isotropic at long wavelengths,** with λ = μ = √3k/4: shear speed v_T = √(3/8) ≈ 0.612, pressure speed v_L = √(9/8) ≈ 1.061. No wave travels faster than v_L, so v_L is the first signal's speed.
- **A thin strip:** stretching travels at the bar speed 1; bending has no single speed, and a long bending wave is slow.

## Decided so far

From the brief (the user's, Dec 6 2026), open to change, since the brief is a start and not a contract:

- **2D, particles joined by central bonds:** springs that push or pull only along the line between two particles.
- **A triangular lattice** for the rod: a square lattice with only central springs has floppy shear modes.
- **Damping is a dashpot on each bond,** a force along the bond proportional to how fast it stretches. **Rule (the user's): never global drag on velocities,** which removes angular momentum and would fake the result.
- **Velocity Verlet,** time step at most about 0.05·√(m/k) for the stiffest spring, checked by halving it.
- **The dashpots are stepped by splitting** (the user's choice, Dec 6 2026; scheme C in [research/INTEGRATOR.md](research/INTEGRATOR.md)). Each step is half a dashpot step, velocity Verlet for the springs alone, then the other half dashpot step. In a dashpot step the positions stay fixed, and each bond's stretching speed decays exactly, as exp(−c(1/mᵢ + 1/mⱼ)τ). The bonds are updated in groups that share no particle, in a fixed order, reversed for the second half. Why: second order, stable at any damping, the dashpot part only removes energy, cheap, and plain loops for Caracal. L stays exact to rounding in it, as in any step built of kicks along bonds and straight drifts.
- **The damping strength c is chosen by each simulation's purpose and printed on its figure** (the user's choice, Dec 6 2026; option B in [research/DAMPING.md](research/DAMPING.md)). Weak, about c = 0.5, where the wave is the point (simulation 2's animation, the arrival time); strong, about c = 50, where only the settled state counts (the final ω). Why: no single c both keeps the front sharp and settles the wobble within a few crossings, for any body and any damping that keeps L. The settled state doesn't depend on c, since L is exact, and runs stay short.
- **"Settled" means the wobble energy has fallen below 1e-6 of the energy the push put in** (the user's choice, Dec 6 2026; [research/DAMPING.md](research/DAMPING.md)). The wobble energy is the total energy minus the kinetic energy of the best-fit rigid slide and turn. Why: once the push is over it can only fall, so the line is crossed once; it is measurable in any run; it doesn't use the predicted ω to decide when to measure ω; and it leaves ω within about 0.1 % of L / I (an estimate, not derived).
- **Two times, each against its own prediction** (the user's choice, Dec 6 2026; [research/LATTICE.md](research/LATTICE.md)). The **arrival time** is the far end's first motion above a small threshold, against the first signal, L / v_L. The **spin-up time** is when the measured ω first reaches J·d / I, against the bending time, set by the slowest bending wobble (0.01955 in the 40 × 6 rod, 9 % below beam theory; period about 321, 9 crossings). Why: a sideways push is felt at the far end almost at once, but the turning takes several crossings because the body has to bend, and the figures should show both. "First reaches" barely depends on weak damping, so it also defines simulation 3's spin-up time.
- **Figures:** `out/` is generated and git-ignored; each simulation writes the figures the README shows straight into `docs/figures/` as well, so a rerun refreshes them (the user's choice, Dec 6 2026). Why: the repo stays small, as git would keep every old version of every image and animation; a change to a README figure is a deliberate commit; the CSVs need no committing, since runs are deterministic and Caracal can compare against a fresh run.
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
| The first signal reaches the far end | arrival = L / v_L, v_L = √(9/8)·a√(k/m) | 2 |
| Spin-up takes bending time | ω first reaches J·d / I at a fixed fraction of 2π / ω_bend, the fraction derived before simulation 2 is built | 2 |
| Both times against stiffness | each ∝ 1 / v_s, slope −1 on log-log axes, the shape fixed | 3 |
| The error of τ = Iα against how fast the force changes | ∝ (T / t_force)², slope about 2 | 5 |
| A non-central "copy the force" rule breaks L | L not conserved | 6 |
| The least a body must bend to start turning: a lower bound, not an equality; α = τ / I, the push through the surface | peak strain ≥ K·αR² / v², K and v set by the route ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)): ½ with the fastest wave (causal), ⅛ with shear (a disc pushed evenly round its rim); which one to test is still open | 7 |
| The fastest spin-up before bonds break | α_max ≈ ε_break v² / (K·R²), with the same K and v | 7 |

## Still open

Each waits for its phase-1 research, then the user's choice:

- **Breaking bonds** (simulation 7) change the model: the breaking strain ε_break, whether a broken bond stays broken, and whether it lives in the shared package or in simulation 7 alone.
- **Which minimum-strain bound simulation 7 tests, and how it pushes** ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)): the contact route (exact, textbook, shear speed) or the causal route (the brief's ½, the fastest wave, the one that carries over to c); a push on one particle (its peak grows as αR³) or spread over the rim (αR²). The bound needs the push to come through the surface: a torque on every particle spins a body up with no strain.
