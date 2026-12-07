# Damping strength: settling against a sharp wave

Research for phase 1's sixth step (`ROADMAP.md`, branch `damping-strength`). The dashpots must kill the wobble so the body settles into rigid rotation, without hiding the deformation wave the project is about. This note shows that no single strength does both, why that holds for any body, and what "settled" can mean as a number. Derived and measured Dec 6 2026; units m = a = k = 1, dashpot strength c in units of √(km).

## The answer in short

- **One c can't do both.** On the 40 × 6 rod:
  - the compression pulse stays a sharp travelling front only for c up to about 0.5 to 2;
  - the bending wobble settles to 1e-3 of the energy put in within a few crossings only for c near 50.
- **It isn't the rod's thin shape.** Squatter bodies narrow the gap but never close it (table below). Each crossing damps the slowest wobble by about (the front's spread / the body's size)², so a sharp front means slow settling for any shape.
- **"Settled" can be one number for every run:** the wobble energy as a fraction of the energy the push put in. As first proposed here, the total energy minus that of the best-fit rigid slide and turn; revised to the kinetic part alone, held below the line for half the slowest period, as a spinning body's steady stretch never decays ([METHOD.md](../METHOD.md)).
- **The user chose B** (Dec 6 2026, recorded in `METHOD.md`), as Claude recommended: c set by each simulation's purpose, weak (about 0.5) to show the wave, strong (about 50) for the settled state, printed on each figure. The user also chose "settled" as wobble energy below 1e-6 of the energy put in, then moved the line to 1e-9 the same day, as 1e-6 left the far end's ω 0.30 % off ([METHOD.md](../METHOD.md)).

## Why bond dashpots are a viscous solid

A dashpot along a bond pulls in proportion to how fast the bond stretches, just as its spring pulls in proportion to how far. So the matching that gave the springs' elastic constants ([LATTICE.md](LATTICE.md)) gives the dashpots' viscosities. They equal the elastic constants times c/k, with strain rate in place of strain. A continuum with stress = elastic part + viscous part is a **Kelvin–Voigt solid** *(the name from memory)*. Its waves can be read off the modes directly.

- **Each mode is a damped oscillator.** At the rest shape the damping matrix is c/k times the stiffness matrix ([INTEGRATOR.md](INTEGRATOR.md)). So a mode of frequency ω₀ obeys q̈ + c·ω₀²·q̇ + ω₀²·q = 0, with damping rate γ = c·ω₀² and damping ratio ζ = c·ω₀ / 2.
- **The cutoff:** a mode still swings only while ζ < 1, so only for ω₀ < 2 / c. For a wave at speed v, that means only wavelengths longer than π·c·v travel. Shorter ones creep like heat. At c = 50 the cutoff wavelength is 167 spacings for the compression wave, longer than the rod. Every compression mode of the rod is overdamped.
- **How a front smears.** Long waves (wavenumber q, ω₀ = v·q) decay as exp(−c·v²·q²·t / 2). That turns a sharp front into a smooth step of width σ = √(c·v·x) after it has travelled a distance x. *(Derived here, from the dispersion relation.)*
- **The general clash.** The slowest wobble's energy falls as exp(−c·ω₀²·t). Over one crossing time L / v that is a factor exp(−(σ/L)²·(ω₀L/v)²), with σ the front's spread at the far end.
  - ω₀L / v is the slowest wobble in units of the crossing: 0.72 for the 40 × 6 rod, 2.15 for a near-square body (measured below). It can't be much above π, the lowest compression mode of a free bar (π·v_bar / length, matched by the strip's to 1.3 % in [LATTICE.md](LATTICE.md)).
  - A front spread of a quarter of the body, σ / L = ¼, then needs about 28 crossings to settle by 1e-3 in the near-square body, and about 210 in the rod.
- **The same holds for any local damping that keeps L,** not only for nearest-neighbour dashpots. Damping that keeps L acts on relative velocities, so at long wavelengths it is a viscosity, with a rate growing as q². That is the reason dissipative particle dynamics conserves both momenta and yields a viscous fluid *(from memory; a review in a search snippet says DPD keeps both momenta "due to the pairwise nature of the interactions … and the dependence on relative velocities")*.

### Escape routes, and why they're shut

- **Drag on each particle's velocity** (mass-proportional damping) damps slow modes as hard as fast ones. Engineering software pairs it with the stiffness term for that reason: the stiffness term "heavily damps" the higher modes, the mass term barely touches them (Autodesk's Rayleigh damping help page, read in a search snippet). It removes angular momentum, so the user's rule forbids it.
- **Long dashpots, joining particles far apart,** damp evenly and keep L. But a dashpot passes force along its whole length at once. Joining the far end to the pushed end would let it feel the push before any wave arrives, which is exactly what the project shows can't happen. Left out for that reason.
- **A squatter body** helps by a factor of three in ω₀L / v, but doesn't close the gap (table below). Which wave sets the rod's times was settled later: both, each with its own time (`METHOD.md`, "Two times").

## Measured on the rod

Scratch check, not a simulation: a small push is linear, so each mode's response was computed exactly, with no time step. The 40 × 6 rod has 240 particles, 629 bonds and 3 zero modes (the rigid slide and turn). Its slowest wobble is ω₀ = 0.01955, as in [LATTICE.md](LATTICE.md), and its fastest 2.408. The figure was `out/damping_scan.png`, with `damping_scan.csv` beside it.

**Modes overdamped, of 477:**

| c | 0.5 | 2 | 5 | 20 | 50 |
|---|---|---|---|---|---|
| Overdamped | 0 | 381 | 460 | 473 | 476 |
| ζ of the slowest wobble | 0.005 | 0.020 | 0.049 | 0.20 | 0.49 |

**Sideways kick** (unit velocity across the rod, on one corner particle): when the wobble energy falls below a fraction of the energy put in, in time units. One pressure-wave crossing is 37.

| c | below 1e-2 | below 1e-3 | below 1e-6 |
|---|---|---|---|
| 0.5 | 2370 | 13 998 | past 20 000 |
| 2 | 607 | 3520 | 12 539 |
| 5 | 240 | 1423 | 5003 |
| 20 | 57 | 340 | 1280 |
| 50 | 19 | 162 | 526 |

- Most of the kick's energy goes into fast modes and is gone within a few tens of time units, even at c = 0.5. The last few percent sit in the slowest bending wobble. On a log scale the tail is straight, with slope c·ω₀², as predicted.

**End kick** (unit velocity along the rod, on the left end's six particles): the strain along the rod when the front should have travelled 30 spacings.
- **c = 0:** the front is at 30, followed by ringing from the lattice's own dispersion.
- **c = 0.5:** a clean pulse with its front at 30. The best of the runs for showing the wave.
- **c = 2:** a broader pulse, still visibly travelling.
- **c = 5:** a broad, shallow dip with no front left.
- **c = 20 and 50:** a nearly even squeeze over the whole rod. The wave is gone.

A one-number pulse width (the spread of strain²) was tried and dropped: the ringing at c = 0 and the rod's ends spoil it.

**Other shapes of about 240 particles,** the c needed for the wobble to settle by 1e-3 within 10 crossings against the largest c that keeps the front's spread under a quarter of the body (σ ≤ L / 4, so c ≤ L / 16v):

| Body | ω₀ | ω₀L / v | c to settle ≥ | c for a sharp front ≤ |
|---|---|---|---|---|
| 40 × 6 | 0.0195 | 0.72 | 49 | 2.3 |
| 24 × 10 | 0.0714 | 1.55 | 6.2 | 1.4 |
| 20 × 12 | 0.1035 | 1.85 | 3.6 | 1.1 |
| 16 × 15 | 0.1521 | 2.15 | 2.1 | 0.9 |

## What "settled" means

- **The wobble energy,** as first proposed: the total energy minus the kinetic energy of the best-fit rigid slide and turn. In the linear picture each mode's energy can only fall once the push is over, since the dashpots only remove it, so the threshold is crossed once. What the linear picture misses: a spinning body holds a steady stretch, whose energy never falls, so the definition was revised ([METHOD.md](../METHOD.md)).
- **The threshold sets the precision.** A wobble holding a fraction f of the energy moves ω by roughly √f of itself *(an estimate, not derived)*: f = 1e-6 puts ω within about 0.1 % of L / I. Measured later, the far end's ω was 0.30 % off there, so the line became 1e-9 ([METHOD.md](../METHOD.md)).
- **It is measurable in every simulation,** for any c and any body.

## Near the centre

Simulation 4 pushes the 40 × 6 rod at points along its length, and near the centre the final spin is tiny while the wobble isn't. So is the 1e-9 line fine enough there? Checked Dec 7 2026 from the modes (J = 0.01 upwards, c = 50), for each of the bottom row's 40 particles. The error is in lever arm: the spin of the last 5 columns at the moment that counts as settled, times I / J, minus the true d. The first 5 columns are off by as much the other way, as what is left is the slowest bend.

| Pushed, d from the centre | Settled at | Error in d | Of the final spin |
|---|---|---|---|
| −19.75, the end | 1032.5 | 0.0024 | 0.012 % |
| −9.75 | 745.5 | 0.0049 | 0.05 % |
| −1.75 | 925.5 | 0.0046 | 0.26 % |
| −0.75 | 926.5 | 0.0046 | 0.62 % |
| 0.25 | 926.5 | 0.0047 | 1.9 % |
| 0, shared (below) | 932.5 | 0.0041 | no spin to compare with |

- **The line holds.** The error is at most 0.006 spacings for every push, 0.03 % of the largest lever arm. Only as a share of the spin itself does it grow near the centre, because that spin goes to 0.
- **No particle sits at the centre.** Odd rows are shifted half a spacing, so the centre of mass is at x = 19.75: the nearest particles of the bottom row are 0.75 to its left and 0.25 to its right. A push through the centre can be shared, ¼ on the first and ¾ on the second.
- **Simulated too,** 8 s a run: 0.25465 for the push at 0.25, and 0.00406 for the shared one, as the modes say. L stayed at 0 to 1e-14 of J.

## The choice for the user

- **A: one weak c everywhere** (about 0.5). The wave is seen in every run and nothing changes between figures. Settling the rod to 1e-3 takes about 14 000 time units, 280 000 steps at dt = 0.05; whether that fits in seconds is unknown until the core is built and timed.
- **B: c chosen by each simulation's purpose, stated on each figure.** Weak (about 0.5) where the wave is the point (simulation 2's animation, the arrival time); strong (about 50) where only the settled state counts (the final ω, which is L / I at any c, since L is exact). Runs stay short. The cost: two values to keep track of, and simulation 3's "spin-up time" needs a definition that doesn't depend on c (phase 4).
- **Left out:** a squatter body alone (it narrows the gap but never closes it), drag on velocities and long dashpots (both shut, above).
- **Claude's recommendation: B,** with "settled" as wobble energy below 1e-6 of the energy put in. A would honour one model everywhere, but A's runs are long, and B loses nothing: the settled state doesn't depend on c, and the wave is shown where it matters.

## Sources

- **Rayleigh damping, the stiffness term damping high modes hardest:** Autodesk Simulation Mechanical help, ["Apply Rayleigh Damping to Models"](https://help.autodesk.com/cloudhelp/2014/ENU/SimMech/files/GUID-684C3867-43D4-40C6-B7F8-9FB78E1D29AE.htm), read in a search snippet.
- **DPD keeping linear and angular momentum through pairwise forces on relative velocities:** quoted in a search snippet from a DPD review; the review not read.
- **A Kelvin–Voigt cutoff frequency K / η for driven waves:** [arXiv:2106.08715](https://arxiv.org/pdf/2106.08715), search snippet only. It is the driven (real frequency) twin of the cutoff above; the paper's model not checked against ours.
- The cutoff, the front's spread and the clash per crossing are derived here; the numbers came from the scratch check described above.
