# Theory

The physics the simulations rest on, as decided. Each decision carries who made it and when; a standing rule is in bold. The derivation below is the user's brief ([project.md](../project.md), "The derivation the simulations illustrate"), rewritten with phase 1's research.

## The claim

With a finite signal speed, starting, stopping or changing an object's rotation requires the object to deform. Steady rotation needs only a fixed stretch, which grows as ω²; every change of rotation needs a deformation that has to travel through the body. Rigid rotation is the end state of deformation dying out, not an assumption (the user's brief, Dec 6 2026; the wording of steady rotation the user's choice, Dec 6 2026, as a body of springs spun steadily holds a centrifugal stretch, below).

## The derivation

In 2D: N particles of mass mᵢ at positions **r**ᵢ with velocities **v**ᵢ, neighbours joined by springs and dashpots that act only along the line between two particles. An outside force **F** acts on one particle, k. **R** is the centre of mass, M the total mass.

1. **Momentum enters at once.** Every bond force comes as an equal and opposite pair, so they cancel in the sum: dP/dt = **F** at every instant, mid-wave too.
2. **So does angular momentum.** About the centre of mass, L = Σ mᵢ (**r**ᵢ − **R**) × **v**ᵢ. A bond's pair of forces also lies on one line, so their torques cancel as well: dL/dt = (**r**ₖ − **R**) × **F** = τ. An impulse J at lever arm d puts in L = J·d in the instant it acts, before the far side feels anything. The wave only moves L around inside the body. The dashpots are central too, so they remove energy but never L, and the chosen integrator keeps L to rounding ([research/INTEGRATOR.md](research/INTEGRATOR.md)).
3. **The push travels as a wave.** No wave in the lattice outruns v_L = √(9/8) ([research/LATTICE.md](research/LATTICE.md)), so the far end first moves after L / v_L. A sideways push is mostly bending, so the body actually turns on the time of its slowest bending wobble, several crossings in a thin rod. Those are the two times simulation 2 measures.
4. **The wobble settles.** The dashpots make the body a viscous (Kelvin–Voigt) solid: a wobble of frequency ω₀ dies at the rate c·ω₀² ([research/DAMPING.md](research/DAMPING.md)). Once the push is over, the wobble energy can only fall. Settled means it is below 1e-6 of the energy put in.
5. **The end state is rigid motion.** The triangular lattice is rigid: its only motions that stretch no bond are the 3 of a rigid body, slide and turn ([research/LATTICE.md](research/LATTICE.md)). With the wobble gone, **v**ᵢ = **V** + ω × (**r**ᵢ − **R**). Rigid rotation is where deformation ends up, not an assumption.
6. **The rotation equations.** In that state L = Iω, with I = Σ mᵢ |**r**ᵢ − **R**|². L is exact from step 2, so **ω = J·d / I** for an impulse, whatever c and v_s are.
   - **I is the settled shape's.** A spinning body stretches outward by a strain of about (ωR / v)², so its I is larger than at rest by about that fraction *(an estimate, derived here)*. Pushes are kept small enough for this to stay under the 0.1 % the brief's check allows, or I is measured in the settled state.
7. **Slow forces give τ = Iα.** A force that changes over a time t_force bends the body, so it lags the rigid motion by an angle of about αT², where T is the bending time from step 3 (the quasi-static strain, Reid 1972, [research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)). The lag changes at a rate of about αT² / t_force, while ω itself is about α·t_force. So τ = Iα is out by a fraction of about **(T / t_force)²** *(an estimate, derived here; simulation 5 measures the slope)*.
8. **Changing rotation needs strain.** During the first crossing the pushed side moves while the far side can't know yet, so the body must strain by at least about αR² / v², with a prefactor that depends on the route ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)). Simulation 7 measures it.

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
- **"Settled" means the wobble energy has fallen below 1e-9 of the energy the push put in, and stays below for half the slowest wobble's period** (the user's choice, Dec 6 2026, revised twice the same day; [research/DAMPING.md](research/DAMPING.md)). The line was 1e-6 at first: on an 8 × 4 rod at c = 50 that settled at t = 66 with the far end's ω still 0.30 % off J·d / I. The far end's error goes as about 2.7·√(wobble / rotation energy), so 0.1 % needs about 1e-8; 1e-9 gives about 0.04 %, at t ≈ 140, a margin of 2.5. A second, stricter line only for the brief's check was left out: a figure's final ω at 1e-6 would be off without saying so. How precise the far end is at a given line depends on how much of the push's energy turns into rotation, so simulation 4's pushes near the centre are checked when built. The wobble energy is the kinetic energy minus that of the best-fit rigid slide and turn, the brief's "kinetic energy split". The period is the undamped one, from the body's modes. Why: it is measurable in any run, and doesn't use the predicted ω to decide when to measure ω. The first definition, the total energy minus the rigid kinetic energy, counted the steady centrifugal stretch, which never decays: on an 8 × 4 rod it levelled off at 1.3e-6 or 7.2e-7 of the push's energy, by the corner pushed, so one run never settled; and it grows as ω⁴ against the push's ω², so a strong push never would. The kinetic part falls to 1e-17, but swaps with the springs' energy as it wobbles, so a single dip below the line must not count; hence the wait. Subtracting the stretch of the solved spinning shape was left out for the solver it needs.
- **The brief's last two checks, each where its number makes sense** (the user's choice, Dec 6 2026). The far end's ω is within 0.1 % of J·d / I once settled, at c = 50. Halving dt changes the whole body's ω by less than 1e-6, at a fixed time past settling. Why: around settling the far end still wobbles by a few parts in 10⁴, differently at dt and dt/2 (3.3e-4 apart at t = 120, 7.1e-5 at 200, measured before "settled" was revised), so a 1e-6 check on it would need a settle near rounding and tens of seconds a test. The check on dt is about the end state, the whole body's L / I; the far end's 0.1 % still catches a body that doesn't end up turning together.
- **Two times, each against its own prediction** (the user's choice, Dec 6 2026; [research/LATTICE.md](research/LATTICE.md)). The **arrival time** is the far end's first motion above a small threshold, against the first signal, L / v_L. The **spin-up time** is when the far end's own ω first reaches J·d / I, against the bending time, set by the slowest bending wobble (0.01955 in the 40 × 6 rod, 9 % below beam theory; period about 321, 9 crossings). Why: a sideways push is felt at the far end almost at once, but the turning takes several crossings because the body has to bend, and the figures should show both. "First reaches" barely depends on weak damping, so it also defines simulation 3's spin-up time.
- **The far end's ω is a slide-and-turn fit to the last 5 columns alone** (the user's choice, Dec 6 2026), about as long as the 40 × 6 rod is thick, the patch printed on the figure. Why: the fit to the whole body weighted by mass gives ω = L / I exactly, at every instant (V = P / M likewise), so it reaches J·d / I the moment the push lands, while the far end has not yet moved (checked in a scratch run: equal to every digit printed, the far end's speed 4e-24 at t = 10). The whole-body fit still gives the rigid part of the energy split and the final ω, and is plotted beside the far end's, labelled. The far particle's speed against the rigid motion's was left out: it mixes slide and turn, and one particle catches every short ripple. Simulation 5's ω meets the same trap, as τ = Iα holds exactly for L / I; its measure is decided in phase 5.
- **Figures:** `out/` is generated and git-ignored; each simulation writes the figures the README shows straight into `docs/figures/` as well, so a rerun refreshes them (the user's choice, Dec 6 2026). Why: the repo stays small, as git would keep every old version of every image and animation; a change to a README figure is a deliberate commit; the CSVs need no committing, since runs are deterministic and Caracal can compare against a fresh run.
- **Each spring is linear in its length, with one k for the whole body** (the user's choice, Dec 6 2026). A bond of rest length ℓ₀ stretched to ℓ pulls its two ends together with k(ℓ − ℓ₀), along the line between them. Why: it is the simplest force that stays central at any stretch, and simulation 3 varies k for the whole body; a k per bond is needed by no planned simulation.
- **"Rigid stays rigid" reads as: a spinning body's strain grows as ω², and stays small** (the user's choice, Dec 6 2026, replacing the brief's "no strain appears"). A body of springs spun rigidly must stretch, since its bonds have to pull every particle inward to keep it on its circle: ω²L²/8 at the middle of a rod of length L = N a, N particles a row, since the middle bonds pull in the far half's particles, each needing ω² x towards the centre, and a row stretches at the bar speed 1 (derived in `tests/test_integrator.py`); 7e-5 at simulation 2's final spin, about 6e-4. So the test spins a body at ω and at ω/2, and checks that the largest strain falls by 4, and stays under twice that estimate (a sudden start overshoots the steady stretch at most twice). Why: it states what a spinning elastic body really does, as a law rather than a number, with no new solver; starting from the solved stretched shape, so the strain stays fixed to rounding, was the sharper test left out for the solver only it would need.
- **Dimensionless units:** m = 1, spacing a = 1, k = 1 as the base case; one unit of time is √(m/k).
- **The stretch goal** (the relativistic limit) starts only with the user's go, and never as a clamp on the wave speed.
- **Simulation 7 tests the causality argument** with the sound speed v_s in the role of c: the Newtonian twin of a possibly new relativistic bound.
- **Rule (the user's, Dec 6 2026): nothing is presented as a discovery before the sources are read** (the brief's "What's known and what might be new"). Until then, a result is "not found in the sources checked", never "new". Rotation as what deformation settles into is a framing of standard continuum mechanics, not a claim.

## Predictions the simulations test

Each is derived here, then measured; the README reports both, even when they disagree.

| Prediction | Formula | Simulation |
|---|---|---|
| Angular momentum enters at the instant of the push | dL/dt = (rₖ − R) × F | 1, 2 |
| The final spin | ω = J·d / I, with I of the settled shape (about (ωR / v)² above I at rest) | 1 to 4 |
| The first signal reaches the far end | arrival = L / v_L, v_L = √(9/8)·a√(k/m) | 2 |
| Spin-up takes bending time | ω first reaches J·d / I at a fixed fraction of 2π / ω_bend, the fraction derived before simulation 2 is built | 2 |
| Both times against stiffness | each ∝ 1 / v_s, slope −1 on log-log axes, the shape fixed | 3 |
| The error of τ = Iα against how fast the force changes | ∝ (T / t_force)², slope about 2, T the bending time | 5 |
| A non-central "copy the force" rule breaks L | L not conserved | 6 |
| The least a body must bend to start turning: a lower bound, not an equality; α = τ / I, the push through the surface | peak strain ≥ K·αR² / v², K and v set by the route ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)): ½ with the fastest wave (causal), ⅛ with shear (a disc pushed evenly round its rim); which one to test is still open | 7 |
| The fastest spin-up before bonds break | α_max ≈ ε_break v² / (K·R²), with the same K and v | 7 |

## Still open

- **Facts from memory not yet checked,** none of them behind a prediction yet: a lattice's response before the front arrives falling off faster than exponentially, which route A of the minimum strain needs ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)), so it is checked before simulation 7; short bending waves levelling off near the shear speed (Timoshenko, [research/LATTICE.md](research/LATTICE.md)); bond dashpots as a "Kelvin–Voigt" solid, by that name, and any local damping that keeps L acting as a viscosity, as in DPD ([research/DAMPING.md](research/DAMPING.md)).

The next two belong to simulation 7 and wait for phase 6, when the user chooses with the simulation in view:

- **Breaking bonds** (simulation 7) change the model: the breaking strain ε_break, whether a broken bond stays broken, and whether it lives in the shared package or in simulation 7 alone.
- **Which minimum-strain bound simulation 7 tests, and how it pushes** ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)): the contact route (exact, textbook, shear speed) or the causal route (the brief's ½, the fastest wave, the one that carries over to c); a push on one particle (its peak grows as αR³) or spread over the rim (αR²). The bound needs the push to come through the surface: a torque on every particle spins a body up with no strain.
