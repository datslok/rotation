# Rotation from deformation

Simulations showing that rigid-body rotation is what's left once deformation has settled: the equations of rotation are the slow limit of a body whose parts can only push each other through bonds, at a finite speed.

Written in Python first. Later it becomes a showcase for Caracal (see "Porting to Caracal" at the end), so write the code the way Caracal will want it.

## The claim

In our universe, with the speed of light finite, **starting, stopping or changing an object's rotation requires the object to deform.** A push reaches the far side of the object only as a deformation wave travelling at the material's sound speed. Steady rotation needs no deformation; changes in rotation do.

Background:

- Relativity rules out perfectly rigid bodies. The most rigid motion it allows is *Born rigidity*, and by the Herglotz–Noether theorem a Born-rigid body can translate but cannot change its rotation. Any real spin-up goes through deformation.
- Sound speed has an upper limit set by fundamental constants (Trachenko et al., *Science Advances* 2020): about 36 km/s. Deformation, not light, is the real bottleneck in every material.
- In Newton's idealised world (infinite signal speed, infinitely stiff bodies allowed), a rigid body starts rotating instantly. The simulations show that limit as the end point of a sequence, never as a separate case.

## The derivation the simulations illustrate

2D. N particles, masses mᵢ, positions **r**ᵢ, velocities **v**ᵢ. Neighbours joined by bonds that push or pull **along the line between the two particles** (central forces). An external force **F** acts on one particle k.

1. **Momentum.** Bond forces cancel in pairs, so d**P**/dt = **F** at every instant, even mid-wave.
2. **Angular momentum.** About the centre of mass **R**, L = Σ mᵢ (**r**ᵢ − **R**) × **v**ᵢ. Bond forces are equal, opposite and on the same line, so their torques cancel: dL/dt = (**r**ₖ − **R**) × **F** = τ. The push puts angular momentum in **immediately**, before the far side feels anything. The wave only redistributes it.
3. **Settling.** Internal friction in the bonds damps the wobble over a few crossing times T ≈ size / v_s. Friction is internal and central, so it removes energy but not L.
4. **End state.** The only motion with no stretching is slide plus turn: **v**ᵢ = **V** + ω × (**r**ᵢ − **R**). Rigid rotation is the end state of deformation dying out, not an assumption.
5. **Equations.** In that state L = Iω with I = Σ mᵢ |**r**ᵢ − **R**|². A short impulse J at lever arm d gives **ω = J·d / I**. A force that changes slowly compared with T gives **τ = Iα**, with corrections that grow as the force gets faster relative to T (predicted to scale as (T / t_force)², which simulation 5 has to check rather than assume).

## Simulations

Each one gets its own script, a short README section saying what it shows and why, and the figures or animations it produces. Order matters: each builds on the one before.

### 1. The dumbbell
Two particles joined by one stiff spring. Push one sideways with a short impulse.
- Plot L(t): a step at the moment of the push, flat afterwards.
- Plot ω(t): wobbles, then settles at J·d / I.
- Show that the far particle gets **no sideways force** at the first instant: the spring pulls along the rod.

### 2. The rod: watch the wave
A 2D body (a rod or plate, roughly 40 × 6 particles) made of a **triangular lattice**. A square lattice with only central springs has floppy shear modes and isn't rigid; a triangular one is. Short off-centre impulse near one end.
- Animate the particles, coloured by bond strain, so the deformation wave is visible crossing the body.
- Plot L(t), ω(t) and the kinetic energy split into "rigid" (best-fit slide + turn) and "wobble" (everything else). Wobble should decay, rigid should stay.
- Measure the wave's arrival time at the far end and compare with the sound speed the lattice predicts (for a 1D chain, v_s = a√(k/m); work out or measure the triangular-lattice value, don't guess it).

### 3. The stiffness sweep: the limit
Repeat simulation 2 for spring constants spanning several orders of magnitude.
- Plot spin-up time against v_s on log-log axes: slope −1 (spin-up time ≈ size / v_s).
- Plot final ω against v_s: flat at J·d / I.
- This is the key figure: stiffer bodies start turning faster and end at the same spin. Infinite stiffness is the limit "starts instantly", never "doesn't start".

### 4. Where you push
Same body, same impulse, applied at different points from the centre of mass outwards.
- Through the centre: slides, ω stays 0.
- Off-centre: final ω grows linearly with lever arm d.

### 5. Slow and fast forces: when τ = Iα holds
Replace the impulse with a smooth force pulse of duration t_force (for example a Gaussian), from much shorter than T to much longer.
- Compare the simulated ω(t) with the rigid-body prediction from τ = Iα.
- Plot the error against T / t_force, log-log. Measure the slope; the derivation predicts about 2. Report what comes out, whatever it is.
- This shows the rotation equations as an effective theory: exact for slow forces, failing exactly where deformation matters.

### 6. The wrong force law
The tempting rule "when particle A is pushed, particle B instantly feels the same force in the same direction" instead of central bonds.
- Show that it creates or destroys angular momentum out of nothing (L is not conserved).
- Point made: it's the *direction* of internal forces that allows rotation, not their speed. A non-central "copy the force" rule is what would forbid rotation, and it breaks angular momentum conservation to do it.

### 7. The least a body must bend to start turning
The causality argument behind the claim, tested in the lattice with the sound speed v_s in the role of c.

During the first crossing time R / v_s, the pushed side accelerates while the far side can't know yet. With angular acceleration α and size R, that predicts a **minimum peak strain of about αR² / (2 v_s²)**, whatever the details of the push. It also predicts a **maximum angular acceleration** before bonds stretch past a breaking strain ε_break: α_max ≈ 2 ε_break v_s² / R².

- Spin the body up with smooth torques of different strengths and durations. Record the peak bond strain against αR² / v_s².
- Check whether the measured peak strain stays above the predicted line (it's a lower bound, not an equality). Find the real prefactor by fitting; report it, don't force ½.
- Add a breaking strain (bonds removed past ε_break) and find the α at which the body starts to break. Compare with α_max.
- Why it matters: in the real world v_s ≤ c, so the same argument with c gives a material-independent lower bound on strain for starting rotation, and a maximum angular acceleration of roughly c² / R². That relativistic version is the part that might be new (see "What's known" below). This simulation is its Newtonian twin and checks the reasoning.

### Stretch goal: the relativistic limit
Only if it can be done honestly. A Newtonian lattice can't show Born rigidity or the speed-of-light cap, so don't fake it with a clamp on the wave speed. Options worth researching first: a 1D relativistic chain, or simply a figure of the Trachenko bound against measured sound speeds of real materials. Ask before starting.

## What's known and what might be new

Checked on Dec 6 2026. Don't present anything below as a discovery without reading the sources first.

- **Known:** a Born-rigid body can't be spun up from rest (Herglotz 1909, Noether 1909; Ehrenfest's paradox). Changing rotation needs deformation.
- **Known:** the total strain at the rim once spinning is about v² / 2c², from length contraction along the rim (Ehrenfest 1909).
- **Known:** the stretching of the rim *during* spin-up has been computed for particular acceleration programs: Grøn, *Foundations of Physics* 9, 353 (1979); Pascual-Sánchez et al., arXiv gr-qc/0312087.
- **Known, related:** a rod accelerated in a straight line can't stay rigid beyond a ≈ c² / L (the Rindler horizon).
- **Not found:** a general, material-independent *lower bound* on strain as a function of angular acceleration (about αR² / 2c²), and the maximum angular acceleration about c² / R² that follows. Possibly new, possibly in Grøn 1979 or the rigid-rod literature; read those before claiming it.
- **Framing, not physics:** rotation as what deformation settles into, with τ = Iα derived as an effective theory, is standard continuum mechanics arranged in an unusual order. It's the point of the project as a showcase, not a claim of novelty.

## How to build it

- **Python 3, numpy, matplotlib.** Nothing else unless asked. Animations with matplotlib's `FuncAnimation`, saved as `.mp4` (or `.gif` if ffmpeg is missing).
- **Integrator: velocity Verlet.** It is symplectic and conserves L to rounding for central forces, which every check below relies on. Time step at most about 0.05·√(m/k) for the stiffest spring; check that halving it changes nothing visible.
- **Damping must be central.** Use a dashpot on each bond, a force along the bond proportional to the rate the bond is stretching. **Never** global drag on velocities: that removes angular momentum and would fake the result.
- **The impulse:** add J directly to one particle's velocity in one step (Δv = J / m), or a force over a few steps for simulation 5.
- **Units:** dimensionless (m = 1, spacing a = 1, k = 1 as the base case). State in each README section what one unit of time is (√(m/k)).
- **Shared code** in one module: building the lattice, forces, the integrator, centre of mass, L, I, the best-fit rigid motion (least squares for **V** and ω), the energy split. Each simulation is a short script that uses it.

## Checks (tests that must pass)

- Total momentum and angular momentum are conserved to about 1e-10 relative between pushes, with damping on.
- After the impulse, L equals J·d to the same precision.
- Final ω matches J·d / I to within 0.1 % once the wobble is gone.
- A rigid rotation fed in as the starting state stays rigid: no strain appears.
- Halving the time step changes the final ω by less than 1e-6 relative.
- Simulation 6's rule fails the L check, on purpose; its test asserts that it does.

Write these as `unittest` tests and run them before calling anything done.

## Working rules

- **Why before how.** Every README section starts with what the figure shows and why it matters, then how it was made.
- **Mark what's derived and what's measured.** If a result is predicted by the derivation, say so, then report what the simulation actually gave, even when they disagree. Don't tune parameters until a prediction "comes out".
- **Don't hard-code an expected answer into a plot.** Prediction lines are drawn from the formula, results from the simulation, and both are labelled.
- **Plain, conversational English** in READMEs and comments, short sentences.
- Ask before adding dependencies, changing the physics model, or starting the stretch goal.

## Layout

```
rotation/
  project.md          this file
  README.md           what the project shows, one section per simulation, with the figures
  rotation/           shared code (lattice, forces, integrator, measurements)
  sims/               01_dumbbell.py ... 07_minimum_strain.py
  tests/              unittest tests
  out/                figures and animations (generated, not hand-edited)
```

## Porting to Caracal

The Python version is the reference: once Caracal can run it, the same simulations should be rewritten in Caracal and produce the same numbers. To make that easy:

- Plain loops and numpy arrays only: no classes with inheritance, no dynamic tricks, no pandas.
- Fixed-size, typed data where possible: arrays of float64 positions and velocities, an array of bonds as index pairs.
- Keep the physics in pure functions (forces in, accelerations out) separate from plotting.
- Write the numbers to plain text or CSV files as well as plotting them, so a Caracal run can be compared with the Python one value by value.
- Name things the way the maths does (`ω`, `τ`, `I`, `L` in comments and docs; ASCII names in Python such as `omega`, `tau`), so the Caracal version can switch to its own Unicode names (`ω`, `τ`, `v₀`) one for one.
