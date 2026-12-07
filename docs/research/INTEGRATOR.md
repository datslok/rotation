# Stepping springs with dashpots: what keeps L exact

Research for phase 1's fifth step (`ROADMAP.md`, branch `verlet-dashpots`). Velocity Verlet needs the new forces to finish the new velocities. A dashpot's force depends on those very velocities, so the plain scheme chases its own tail. This note shows what stays exact for angular momentum L whatever is done about it, and compares three ways to do it. Researched and checked Dec 6 2026; units m = 1, a = 1, k = 1, dashpot strength c in units of √(km).

## The answer in short

- **L is exact in all three schemes, to rounding, at any damping.** Every step is made of two moves, and neither can change L:
  - kicks, equal and opposite along a bond;
  - drifts, each particle moving along its own velocity.

  Measured: |ΔL| never above 3 · 10⁻¹⁴.
- **What differs is accuracy, stability and cost:**

  | | A: dashpot at the half-step velocity | B: the step solved exactly | C: split, each bond's dashpot exact |
  |---|---|---|---|
  | Accuracy | first order: halving dt halves the error | second order: halving dt quarters it | second order |
  | Strong damping | unstable unless dt < about 1/(3c) | stable | stable; the dashpot part can only remove energy |
  | Cost a step | one force pass | a linear solve over all particles | two cheap passes over the bonds |
  | In the literature | Groot & Warren's scheme with λ = ½ | "self-consistent" schemes | Shardlow's splitting, without the noise |

- **The damping is far from even across modes.** A dashpot along each bond damps a mode of frequency ω in proportion to ω²:
  - in the 40 × 6 rod, the fastest wiggle feels about 15 000 times the damping of the slowest bending wobble;
  - so damping the wobble within a few crossing times needs a large c, and then scheme A needs a tiny time step.
- **The user chose C** (Dec 6 2026, recorded in `METHOD.md`), as Claude recommended: for its stability, order and cost, and because it ports to Caracal as plain loops. A was left out of the choice: to match C's accuracy it needs a smaller step, so it is slower as well as unstable at strong damping.

## Why L can't change

Two kinds of move, each exact by itself, so any sequence of them is exact too.

**A kick along a bond.** A bond between particles i and j changes their velocities by +p·e/mᵢ and −p·e/mⱼ, where e is the unit vector along the bond and p any number.
```
ΔL = rᵢ × (p e) − rⱼ × (p e) = (rᵢ − rⱼ) × p e = 0,   since e lies along rⱼ − rᵢ
```
- p can be anything: the spring's pull, the dashpot's, or both, and it may depend on the velocities. Only its direction matters.
- The same kick leaves the momentum P unchanged too, since the two impulses cancel.

**A drift.** Each particle moves in a straight line, x → x + h·v, with its velocity unchanged.
```
ΔL = Σ m (x + h v) × v − Σ m x × v = h Σ m v × v = 0
```
- A vector crossed with itself is zero.

**So** velocity Verlet (a half-kick, a drift, a half-kick) keeps L exact for central forces of any kind, velocity-dependent ones included. That holds as long as every kick acts along the bonds at the positions where it is applied. Rounding is the only error left.

**What the sources say:**
- DPD, dissipative particle dynamics, the simulation field that met this problem first, states the conservation for the equations, not for the step. Leimkuhler & Shang, "On the numerical treatment of dissipative particle dynamics and related systems" (2014), [arXiv:1405.4839](https://arxiv.org/abs/1405.4839), §2.1: "both total and angular momenta are conserved" (read).
- Shang, "Accurate and efficient splitting methods for dissipative particle dynamics", *SIAM J. Sci. Comput.* 43, A1929 (2021), [arXiv:2005.05260](https://arxiv.org/abs/2005.05260), §1.1: "both linear and angular momenta are conserved in DPD" (read).
- Its pairwise steps change pᵢ and pⱼ by equal and opposite amounts (its eqs. 22a and 22b). The paper doesn't state that as a conservation claim; the derivation above is Claude's.
- **Periodic boundaries break L:** "the angular momentum will not be conserved if … periodic boundary conditions" are applied (Shang 2021, §1.1, read). Our bodies float free, so this doesn't apply.

## The three schemes

**A: the dashpot at the half-step velocity.**
- The step: half-kick with the old forces; drift; new forces, with the dashpot evaluated at the half-step velocity; half-kick.
- This is Groot & Warren's modified velocity Verlet, *J. Chem. Phys.* 107, 4423 (1997), with their tuning factor λ = ½.
- As Vattulainen, Karttunen, Besold & Polson describe it, *J. Chem. Phys.* 116, 3967 (2002), [arXiv:cond-mat/0211332](https://arxiv.org/abs/cond-mat/0211332), §III.A (read): λ is "a phenomenological tuning parameter", and Groot and Warren "found that λ = 0.65 works better than λ = 1/2". The original paper was not read.
- A λ tuned until results look right would break this project's rule against tuning. So only λ = ½ is considered.

**B: the step solved exactly.**
- The dashpot force is linear in the velocities, so the second half-kick is a linear system, (1 + ½dt·C) v = right side. C is the damping matrix, built like the stiffness matrix.
- Vattulainen et al. found that integrators which take "the velocity dependence of dissipative forces" into account do best (abstract, read).
- They solve it by iteration ("self-consistently through functional iteration", §III.B, read): 3 rounds a step at Δt = 0.01, and 20 rounds at Δt = 0.10.
- Here it was solved directly, with a dense matrix (numpy has no sparse solver).

**C: split, each bond's dashpot exact.**
- The step: half a dashpot step; velocity Verlet for the springs alone; half a dashpot step, its bonds taken in reverse order.
- In a dashpot step the positions stay fixed. One bond at a time, the two particles' relative velocity along the bond decays exactly as exp(−c(1/mᵢ + 1/mⱼ)τ), and their shared motion is untouched.
- **So the dashpot part can only remove energy:** each bond's update shrinks one relative velocity and keeps the pair's centre-of-mass velocity.
- This is Shardlow's splitting, *SIAM J. Sci. Comput.* 24, 1267 (2003), without its random force. It was seen in Leimkuhler & Shang's eq. (24) and Shang's eq. (22); Shardlow's own paper was not read.
- One difference: in DPD each pair is solved approximately (Shang: "weak second order"). Without noise, our bond update is exact.
- **The order of the bonds matters,** since each update sees the last. To keep it deterministic (rule 10) and fast:
  - the bonds go into groups that share no particle, 6 groups for the triangular strip;
  - each group is updated at once, in a fixed order, and reversed for the second half.
- Reversing makes the step symmetric, which is what gives second order.
- Shang reports VV-type schemes "rather similar" to Shardlow's in performance (§2.1, read).

## Damping is far from even across modes

At the rest shape, the damping matrix is the stiffness matrix times c/k: both add up e·eᵀ over the same bonds. So each vibration mode of frequency ω feels its own damping rate γ = c·ω²/m. Engineers call this stiffness-proportional damping (the name confirmed in [DAMPING.md](DAMPING.md)'s sources).

- **The damping ratio** of a mode, ζ = γ / 2ω = c·ω/2 (m = k = 1), grows with frequency.
- **In the 40 × 6 rod** ([LATTICE.md](LATTICE.md)):
  - fastest mode, ω = √6 ≈ 2.45: ζ ≈ 1.22·c;
  - first bending wobble, ω ≈ 0.0196: ζ ≈ 0.0098·c;
  - their damping rates differ by (2.45 / 0.0196)² ≈ 15 600.
- **To damp the wobble** e-fold in about 100 time units (three pressure-wave crossings) needs c·ω²/2 ≈ 0.01, so c ≈ 50. Then the fast modes are overdamped about 60 times. This is a rough sizing for the next step (damping strength), not a decision.
- **Scheme A's limit,** from one mode: the step's 3 × 3 map on (x, v, a) for ω = √6 and γ = 6c, its largest stable dt found by scanning:

  | c | 0 | 0.1 | 1 | 10 | 50 |
  |---|---|---|---|---|---|
  | largest stable dt | 0.8165 | 0.72 | 0.29 | 0.033 | 0.0066 |

  - With no damping it is 2/ω = 0.8165, the usual Verlet limit ω·dt < 2. The limit came out of the scan, not from a source.
  - With strong damping it falls as about 1/(3c).

## Checked numerically

A scratch script, not kept in the repo: a 20 × 4 triangular strip, a sideways impulse of 0.1 on one corner particle, run for 20 time units. The reference is scheme C at dt = 0.00125. "Position error" is the largest distance from the reference at the end.

**L:** |ΔL| ≤ 3 · 10⁻¹⁴ in every run that stayed stable, for every scheme and damping. That is rounding, as derived.

**Order,** position error at c = 0.1:

| dt | 0.1 | 0.05 | 0.025 | 0.01 | 0.005 |
|---|---|---|---|---|---|
| A | 2.1e-4 | 9.7e-5 | 4.7e-5 | 1.8e-5 | 9.1e-6 |
| B | 2.6e-5 | 6.5e-6 | | | |
| C | 2.6e-5 | 6.5e-6 | 1.6e-6 | 2.6e-7 | 6.1e-8 |

A halves with dt (first order); B and C quarter (second order). A is first order because its second half-kick uses the half-step velocity for the dashpot, not the new one.

**C's order at strong damping** (measured Dec 6 2026 with the built `rotation/integrator.py`; an 8 × 4 strip, an impulse of 0.1 on a corner, 10 time units). The ratio is the gap between the end positions at dt and dt/2, over the gap between dt/2 and dt/4, as dt halves from 0.05:

| c | ratios | c·dt at the first ratio's finer step |
|---|---|---|
| 0.5 | 4.00, 4.00, 4.00, 4.00 | 0.0125 |
| 5 | 3.92, 3.98, 4.00, 4.00 | 0.125 |
| 50 | 2.18, 3.15, 3.73, 3.93 | 1.25 |

- **Second order only once c·dt is small,** below about 0.1: at c = 50 that is dt below about 0.006, well under the brief's 0.05. Above it the error falls more slowly, as is usual when one part of a split step is much faster than the step *(from memory: "order reduction" of splitting methods with a stiff part)*.
- **What it costs:** at c = 50 the path through the settling is less accurate at dt = 0.05 than the order suggests. The settled ω doesn't depend on it, since L is exact; the brief's check that halving dt changes the final ω by less than 1e-6 will say whether it matters.

**Strong damping:**
- **c = 10:** A blew up at dt = 0.05 and 0.1, and was stable at 0.025; the single-mode limit is 0.033.
- **c = 50:** A blew up at dt ≥ 0.01 and was stable at 0.005; the limit is 0.0066.
- **B and C** stayed stable everywhere.

**Accuracy under strong damping,** position error at dt = 0.05:

| c | 1 | 10 | 50 |
|---|---|---|---|
| B | 5.2e-7 | 6.3e-5 | 1.6e-3 |
| C | 8.9e-6 | 9.6e-4 | 1.6e-2 |

B is about 10 to 17 times more accurate per step. C closes the gap by halving dt, at a fraction of B's cost.

**Energy:** in no run did the total energy rise from one step to the next, except B at c = 50 and dt = 0.1, in 15 steps. Likely cause *(not checked)*: the trapezoid rule hidden in B flips the sign of a heavily overdamped mode each step instead of killing it.

**Cost** (this machine, 20 × 4 strip, 200 to 400 steps): A and C a fraction of a second; B 2 to 7 s, from its dense solve (one case took 41 s, perhaps the first solve's setup; not checked). On the 40 × 6 strip, B took 19 to 89 s a case.

## Scheme D: the dashpots solved together

Added Dec 7 2026 (branch `rod-settling`), when C turned out to get the settling wrong at strong damping.

**What went wrong.** The 40 × 6 rod, J = 0.01 on a corner, c = 50. "Spun up" is the last time the far end's ω is more than 10 % from J·d / I, read every 0.5; "furthest off" is from the modes' ω, in units of J·d / I:

| | Spun up | Furthest off | Time to run |
|---|---|---|---|
| The modes (no time step) | 356.5 | | |
| C, dt = 0.05 | 668.5 | 1.01 | 14.5 s to t = 1000 |
| C, dt = 0.025 | 377.5 | 0.42 | 14.7 s to t = 500 |
| D, dt = 0.05 | 356.5 | 1.4e-6 | 6.4 s to t = 900 |

Each bond's dashpot is exact alone, but taken in turn each undoes part of what the last did, and the slow bending is damped too little *(Claude's reading, not derived; the numbers are measured)*. At c = 5 and dt = 0.05, C is at most 0.06 off, on a whip of about 5.

**The scheme.** C's step, with every dashpot solved at once. With s the bonds' stretching speeds, positions fixed, ds/dt = −c G s, where G = D M⁻¹ Dᵀ and D turns velocities into stretching speeds. So over a time τ the bonds' impulses are S s, with S = (1 − exp(−c G τ)) / G *(derived here)*.

- **S is made once,** from the rest shape. G holds only masses and the angles between bonds, so it doesn't change as the body turns, and changes by about the strain as it deforms.
- **L and P are exact whatever S is:** the impulses go along the bonds where they are now. Measured drift of L: 4e-15 over 22,000 steps.
- **Its limits:** small strains; a broken or switched dashpot needs a new S; S is dense, 629 × 629 for the rod, and needs an eigenvalue solver, so Caracal's numbers would match closely, not digit for digit.
- **Its own error at large c·dt** is in the fast modes, which creep back slightly too quickly. On the 8 × 4 rod the wobble passes 1e-9 at t = 211, against the modes' 213. The bending, slow and smooth, doesn't notice.

**A check against C:** on the 8 × 4 rod at J = 0.1, "settled" comes at 164.5 with C, 225 with D, and 225.5 with C at dt = 0.005. At c = 5 the two schemes' gap quarters as dt halves, as two second-order schemes' must.

## What this means

Claude's reading, which the user's choice of C followed; D joined it later, for strong damping.

- **L is safe in every scheme,** so the choice is about accuracy, stability and cost, not about honesty.
- **A is ruled out if the damping is strong,** and the mode estimate says it will be. At c ≈ 50 it needs dt < 0.0066, eight times smaller than the brief's 0.05. It is also only first order.
- **B is the most accurate per step,** but costs a linear solve every step. In numpy that solve is dense and slow; in Caracal it would need a sparse solver.
- **C is stable at any damping, second order, cheap, and only removes energy.** It is plain loops over groups of bonds, so it ports to Caracal one for one. Its cost: the bond groups are one more thing to build and test, and the result depends on their fixed order, at the level of the step's error.
