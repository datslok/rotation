# Theory

The physics the simulations rest on, as decided. Each decision carries who made it and when; a standing rule is in bold. The derivation below is the user's brief ([project.md](../project.md), "The derivation the simulations illustrate"), rewritten with phase 1's research.

## The claim

With a finite signal speed, starting, stopping or changing an object's rotation requires the object to deform. Steady rotation needs only a fixed stretch, which grows as ω²; every change of rotation needs a deformation that has to travel through the body. Rigid rotation is the end state of deformation dying out, not an assumption (the user's brief, Dec 6 2026; the wording of steady rotation the user's choice, Dec 6 2026, as a body of springs spun steadily holds a centrifugal stretch, below).

## The derivation

In 2D: N particles of mass mᵢ at positions **r**ᵢ with velocities **v**ᵢ, neighbours joined by springs and dashpots that act only along the line between two particles. An outside force **F** acts on one particle, k. **R** is the centre of mass, M the total mass.

1. **Momentum enters at once.** Every bond force comes as an equal and opposite pair, so they cancel in the sum: dP/dt = **F** at every instant, mid-wave too.
2. **So does angular momentum.** About the centre of mass, L = Σ mᵢ (**r**ᵢ − **R**) × **v**ᵢ. A bond's pair of forces also lies on one line, so their torques cancel as well: dL/dt = (**r**ₖ − **R**) × **F** = τ. An impulse J at lever arm d puts in L = J·d in the instant it acts, before the far side feels anything. The wave only moves L around inside the body. The dashpots are central too, so they remove energy but never L, and the chosen integrator keeps L to rounding ([research/INTEGRATOR.md](research/INTEGRATOR.md)).
3. **The push travels as a wave.** No wave in the lattice outruns v_L = √(9/8) ([research/LATTICE.md](research/LATTICE.md)), so the far end first moves at about L / v_L (a faint tail runs ahead, [SHOWING.md](SHOWING.md)). A sideways push is mostly bending: the far end whips, at many times the final spin, and turns with the body only once the dashpots have taken the wobble away ([research/SPIN_UP.md](research/SPIN_UP.md)). The arrival and the turning together are the two times simulation 2 measures.
4. **The wobble settles.** The dashpots make the body a viscous (Kelvin–Voigt) solid: a wobble of frequency ω₀ dies at the rate c·ω₀² ([research/DAMPING.md](research/DAMPING.md)). Once the push is over, the wobble energy can only fall. Settled means it is below 1e-9 of the energy put in, and has stayed below for half the slowest wobble's period ([METHOD.md](METHOD.md)).
5. **The end state is rigid motion.** The triangular lattice is rigid: its only motions that stretch no bond are the 3 of a rigid body, slide and turn ([research/LATTICE.md](research/LATTICE.md)). With the wobble gone, **v**ᵢ = **V** + ω × (**r**ᵢ − **R**). Rigid rotation is where deformation ends up, not an assumption.
6. **The rotation equations.** In that state L = Iω, with I = Σ mᵢ |**r**ᵢ − **R**|². L is exact from step 2, so **ω = J·d / I** for an impulse, whatever c and v_s are.
   - **I is the settled shape's.** A spinning body stretches outward by a strain of about (ωR / v)², so its I is larger than at rest by about that fraction *(an estimate, derived here)*. Pushes are kept small enough for this to stay under the 0.1 % the brief's check allows, or I is measured in the settled state.
7. **Slow forces give τ = Iα.** A force that changes over a time t_force bends the body, so it lags the rigid motion by an angle of about αT², where T is the bending time from step 3 (the quasi-static strain, Reid 1972, [research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)). The lag changes at a rate of about αT² / t_force, while ω itself is about α·t_force. So τ = Iα is out by a fraction of about **(T / t_force)²** *(an estimate, derived here; simulation 5 measures the slope)*.
8. **Changing rotation needs strain.** During the first crossing the pushed side moves while the far side can't know yet, so the body must strain by at least about αR² / v², with a prefactor that depends on the route ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)). Simulation 7 measures it.

Why the limit of ever-stiffer springs keeps L, how it differs from a push shared instantly and evenly, and which of Newton's assumptions relativity drops: [LIMIT.md](LIMIT.md).

## Prior work

What the sources say, read Dec 6 2026: [research/PRIOR_WORK.md](research/PRIOR_WORK.md).

- **Known:** a Born-rigid body can't be set rotating (Herglotz and Noether, 1910); the strain this forces is computed only for programs imposed from outside, and depends on the final rim speed, not on α (Grøn 1979: "independent of the angular acceleration").
- **The straight-line twin is known:** a pushed body stays near-rigid only for a well below c² / 2R (Medina 2006, by the same crossing-time argument); a Born-rigid rod's front below c² / L.
- **The Newtonian twin's scaling is known:** angular acceleration strains a disc by about αR² / v_s² quasi-statically (Reid 1972, "acceleration stresses"); simulation 7 measures the prefactor.
- **Not found in the sources checked:** the strain bound αR² / 2c² for every material, its twin along a line, aℓ / c², and α_max ≈ c² / R². The elastic treatments (Cavalleri 1968, McCrea 1971, Dewan & Beran 1959) solve steady rotation or assume the acceleration away; McCrea: setting a body in motion "cannot be investigated here".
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
- **How the model is stepped, damped and measured** (the dashpots' two schemes, the strength c, "settled", the arrival and spin-up times, the far end's ω, the brief's checks): the user's choices are in [METHOD.md](METHOD.md).
- **Each spring is linear in its length, with one k for the whole body** (the user's choice, Dec 6 2026). A bond of rest length ℓ₀ stretched to ℓ pulls its two ends together with k(ℓ − ℓ₀), along the line between them. Why: it is the simplest force that stays central at any stretch, and simulation 3 varies k for the whole body; a k per bond is needed by no planned simulation.
- **How each simulation shows its physics** (its pushes, figures, animations, and simulation 6's two invented laws): the user's choices are in [SHOWING.md](SHOWING.md).
- **Dimensionless units:** m = 1, spacing a = 1, k = 1 as the base case; one unit of time is √(m/k).
- **The stretch goal** (the relativistic limit) starts only with the user's go, and never as a clamp on the wave speed.
- **In simulation 7, bonds break** (the user's choice, Dec 7 2026, option H). A spring stretched past ε_break = 0.1 % is gone for good, with its dashpot; squeezing never breaks one. The fastest spin-up is read at the first break; what follows is for watching, and the figure says so, as loose pieces can drift through each other. The rule lives in simulation 7's breaking script only, `sims/07_breaking.py`. Why 0.1 %: a wheel also stretches from spinning, as the square of its spin. For a spin-up over about 5R / v, that is under a tenth of the strain measured at 0.1 %, and about as large as it at 1 % *(a rough estimate)*. Left out: only noting when the first spring would break, which gives the same number and shows nothing.
- **Simulation 7 tests the causality argument** with the sound speed v_s in the role of c: the Newtonian twin of a possibly new relativistic bound.
- **Rule (the user's, Dec 6 2026): nothing is presented as a discovery before the sources are read** (the brief's "What's known and what might be new"). Until then, a result is "not found in the sources checked", never "new". Rotation as what deformation settles into is a framing of standard continuum mechanics, not a claim.

## Predictions the simulations test

Each is derived here, then measured; [MEASURED.md](MEASURED.md) reports both, even when they disagree.

| Prediction | Formula | Simulation |
|---|---|---|
| Angular momentum enters at the instant of the push | dL/dt = (rₖ − R) × F | 1, 2 |
| The final spin | ω = J·d / I, with I of the settled shape (about (ωR / v)² above I at rest) | 1 to 4 |
| The slide, wherever the push lands | V = J / M, from dP/dt = F | 4 |
| The far mass of a dumbbell feels no sideways force at first: the bond tilts and stretches together | sideways k J³t³ / (2ℓ²), along the rod k J²t² / (2ℓ), for t ≪ √(m/k) *(derived here)* | 1 |
| The first signal reaches the far end | arrival = L / v_L, v_L = √(9/8)·a√(k/m) | 2 |
| The far half's share of L, about the point where the centre rested, once settled | the rigid motion's, ¼ for a thin rod *(derived here)*; 24.7 % for the 40 × 6 rod | 2 |
| The push's energy left as sliding and turning, a push on one particle of mass m | J² / 2M + (J·d)² / 2I, out of J² / 2m *(derived here)*; 1.6161 % for the 40 × 6 rod's corner | 2 |
| The far end turns with the body once the wobble dies | the last time its ω is more than 10 % from J·d / I, from the modes, each decaying as ẍ + (c/k) ω² ẋ + ω² x = 0 | 2 |
| Both times against stiffness | each ∝ 1 / v_s, slope −1 on log-log axes, the shape fixed, c ∝ √k; with c fixed, the spin-up time hardly changes | 3 |
| The same small push on springs k times stiffer, c ∝ √k | the same bending, √k times smaller and √k times sooner ([LIMIT.md](LIMIT.md)) | 6 |
| The error of τ = Iα against how fast the force changes | ∝ (T / t_force)², slope about 2, T the bending time, for a force that changes smoothly; ∝ T / t_force, slope 1, for one switched on and off ([SHOWING.md](SHOWING.md)) | 5 |
| A push shared evenly by decree (the brief's "copy the force", made to keep momentum) loses the push's L | L = 0, not J·d ([LIMIT.md](LIMIT.md)) | 6 |
| Dampers across the bonds kill the turning, and momentum is kept | once the body turns as one, L dies at the rate c Σ ℓ² / I *(derived here)*, ℓ the bonds' lengths | 6 |
| The least a body must bend to start turning: a lower bound, not an equality; α = τ / I, the push through the surface | peak strain ≥ K·αR² / v², K and v set by the route ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md)): for the wheel pushed evenly round its rim, ⅛ with the shear speed, ⅓ αR² with the lattice's v_T, though small lattice wheels fall below it; the brief's ½ with the fastest wave is drawn beside it, not a floor for slow pushes | 7 |
| The least a row pushed lengthwise must strain while its far end can't know yet | peak strain ≥ 2·x_rigid(ℓ / v) / ℓ, aℓ / v² for a steady push: twice the brief's *(derived here, to be checked by the user; [research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md), "Route A made sharp")*. Strict along a line; a lattice's faint tail makes it approximate, and strong dashpots break it | 7 |
| The fastest spin-up before bonds break | α_max ≈ ε_break v² / (K·R²), with the same K and v | 7 |

## Still open

- **The causal bound awaits the user's check:** the counting argument for 2X / ℓ, and, for its version with the speed of light, that the centre of mass may be read as the centre of energy to leading order ([research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md), route A). The train's page states both.
- **Facts from memory not yet checked,** none of them behind a prediction yet: short bending waves levelling off near the shear speed (Timoshenko, [research/LATTICE.md](research/LATTICE.md)); bond dashpots as a "Kelvin–Voigt" solid, by that name, and any local damping that keeps L acting as a viscosity, as in DPD ([research/DAMPING.md](research/DAMPING.md)); "order reduction" as the name for a split step losing its order when one part is stiff, which the measured ratios at c = 50 show ([research/INTEGRATOR.md](research/INTEGRATOR.md)); "standard linear solid" as the name for a dashpot behind a spring of its own, beside the main one ([SHOWING.md](SHOWING.md)).
