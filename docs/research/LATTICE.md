# The triangular lattice: why it is rigid, and how fast it carries a push

Research for phase 1's fourth step (`ROADMAP.md`, branch `triangular-lattice`). The rod in simulations 2 to 7 is a triangular lattice of particles joined by central springs. This note shows why that lattice is rigid when a square one isn't, and derives its wave speeds. Derived and checked Dec 6 2026. Units throughout: particle mass m, spacing a, spring constant k; one unit of speed is a√(k/m), one unit of time √(m/k).

## The answer in short

- **Rigid because triangles can't change shape.** Each particle has about 3 springs, and only 2 are needed to hold it still. The square lattice has exactly 2, with nothing to spare, so it shears freely. Numerically, a 40 × 6 triangular strip has 3 ways to move without stretching a spring, the rigid slide and turn. A 40 × 6 square patch has 46.
- **Two wave speeds, the same in every direction:**
  ```
  shear (sideways) wave:  v_T = √(3/8) · a√(k/m) ≈ 0.612
  pressure wave:          v_L = √(9/8) · a√(k/m) ≈ 1.061
  ```
- **Nothing outruns v_L.** Short waves are slower than long ones, never faster. So v_L is the lattice's "speed of light", the speed of the very first signal.
- **A thin strip adds two more speeds:**
  - Stretching travels along it at the bar speed, a√(k/m) = 1, the same as a 1D chain.
  - Bending has no single speed: long bending waves are slow.
  - A sideways push on the rod is mostly bending. In a 40 × 6 rod the slowest bending wobble takes about 320 time units, against 37 for a pressure wave to cross the rod.
- **What this means for the simulations:** every speed and frequency scales with √(k/m). So simulation 3's slope of −1 holds whichever wave counts, as long as the dashpots grow as √k ([SHOWING.md](../SHOWING.md), "Simulation 3"). The user chose both times, arrival and spin-up ([METHOD.md](../METHOD.md), "Two times").

## Why central springs make it rigid

**Counting.** In 2D each particle has 2 ways to move, and each spring removes at most 1.
- Maxwell's count *(Maxwell, "On the calculation of the equilibrium and stiffness of frames", Phil. Mag. 27, 294 (1864); from memory, not read; the count checked here by the rigidity matrices of 40 × 6 patches: 3 zero modes)*: a frame of N particles and N_B springs has at least 2N − N_B ways to move freely.
- The exact form adds "states of self stress", N_S: spring tensions that balance with no outside force. Lubensky, Kane, Mao, Souslov & Sun, "Phonons and elasticity in critically coordinated lattices", *Rep. Prog. Phys.* 78, 073901 (2015), [arXiv:1503.01324](https://arxiv.org/abs/1503.01324). Read, eq. (5): "N0 = dN − NB + NS", where N0 counts the zero-energy motions and d is the dimension.
- **The tipping point,** in the same paper's abstract: when the average number of springs per particle z is below about 2d, "frames are unstable with respect to internal deformations". In 2D, 2d = 4 springs per particle.
- **The triangular lattice** has z = 6, well above 4, so it is rigid with springs to spare.
- **The square lattice** has z = 4, exactly the tipping point. It has a whole family of floppy motions: any row or column slides rigidly, and shear costs no energy. That is Lubensky et al., §V A, eqs. (51) and (52), seen in a summary of the paper only. One square can lean into a rhombus without stretching a side; a triangle can't.

**A finite piece: Laman's theorem.** Counting on average isn't enough for a finite body, since springs could crowd one corner and leave another loose.
- **Laman's theorem** settles this. A plane frame of n joints in general position is minimally rigid when it has 2n − 3 bars and no part of n′ joints has more than 2n′ − 3. Found by Pollaczek-Geiringer, *ZAMM* 7, 58 (1927); named after Laman, *J. Eng. Math.* 4, 331 (1970). Both as [Wikipedia, "Laman graph"](https://en.wikipedia.org/wiki/Laman_graph) states them, read; the papers not read. The 3 is the body's own slide and turn.
- **Our strip doesn't need the theorem's "general position" caveat.** It can be built one particle at a time, each new particle tied to two already placed that don't lie on a line with it. This is Henneberg's first move (1911, as the same page gives it). Each step adds 2 ways to move and 2 springs that lock them, so the whole stays rigid. The strip's other springs only add stiffness.
- **Checked numerically** (scratch script, not in the repo). The "rigidity matrix" turns small particle motions into spring stretches; its zero modes are the motions that stretch nothing:

  | 40 × 6 patch, nearest-neighbour springs | particles | springs | zero modes |
  |---|---|---|---|
  | triangular strip | 240 | 629 | 3: rigid |
  | square patch | 240 | 434 | 46: 43 floppy |

## Its elastic constants, derived

A uniform strain ε stretches each spring along its unit direction d̂ by a · d̂ᵀεd̂, the strain's component along the spring.
- **Energy per area:** each particle owns 3 springs and an area (√3/2)a². So the energy per area is
  ```
  W = (1 / (√3/2 · a²)) · Σ over 3 directions  ½ k a² (d̂ᵀεd̂)²  =  (k/√3) Σ (d̂ᵀεd̂)²
  ```
- **The step that makes it isotropic:** for three directions 60° apart, the sum of d̂ᵢd̂ⱼd̂ₖd̂ₗ equals (3/8)(δᵢⱼδₖₗ + δᵢₖδⱼₗ + δᵢₗδⱼₖ). The δ symbols are 1 for equal indices and 0 otherwise. The right side has no preferred direction, so neither has W. This is a standard identity for a regular polygon's directions; it is checked numerically below, through the wave speeds.
- **So** W = (√3k/8) [(tr ε)² + 2 ε:ε]. Here tr ε, the strain's trace, is the change of area, and ε:ε sums the squares of its components.
- **Matching** the isotropic form W = ½λ (tr ε)² + μ ε:ε gives the two Lamé constants: **λ = μ = √3k/4.** In 2D they are force per length, so the spacing drops out.
- **The source agrees:** Audoly, Lestringant & Nassar, "Classifying soft elastic lattices using higher-order homogenization" (2025), [arXiv:2507.00630](https://arxiv.org/abs/2507.00630), §4.1, eq. (4.2), λ = μ = √3k/4, read in the PDF. In their words: "The effective medium is an isotropic Cauchy medium".
- **From these:**
  - 2D Young's modulus E = 4μ(λ + μ)/(λ + 2μ) = 2k/√3.
  - Poisson's ratio ν = λ/(λ + 2μ) = 1/3.
  - Bulk modulus λ + μ = √3k/2.
  - E = 2k/√3 for unit-length springs is attributed to Seung & Nelson, *Phys. Rev. A* 38, 1005 (1988), by later papers. Seen in a search snippet only; the paper not read.

## Its wave speeds, derived

**Density:** one mass per area (√3/2)a², so ρ = 2m / (√3a²).

**Long waves, from the continuum:** v_T² = μ/ρ and v_L² = (λ + 2μ)/ρ (the isotropic formulas in [SOUND_SPEED.md](SOUND_SPEED.md)):
```
v_T² = (√3k/4) · (√3a² / 2m) = (3/8) · a²k/m       v_T ≈ 0.612
v_L² = 3 · v_T²              = (9/8) · a²k/m       v_L ≈ 1.061
```
The pressure wave is exactly √3 times faster than the shear wave, because λ = μ.

**Any wavelength, from the lattice itself.** A wave of wavevector q makes each particle move as u·e^{i(q·r − ωt)}. Each of the 6 springs pulls along its own direction, so the frequencies ω are the square roots of the eigenvalues of
```
D(q) = (k/m) Σ over the 6 neighbours δ  (1 − cos q·δ) δ̂δ̂ᵀ
```
For long waves 1 − cos q·δ ≈ ½(q·δ)², and the identity above gives D ≈ (k a²/m)(3/8) q² (1 + 2q̂q̂ᵀ). Its eigenvalues are 9/8 along q and 3/8 across it: the same two speeds, in every direction.

**Checked numerically,** from D(q) at |q| = 10⁻⁴ in seven directions from 0° to 90°: v_T = 0.612372 and v_L = 1.060660 in each, matching √(3/8) and √(9/8) to all six digits.

**Nothing outruns v_L.** A short wave's energy travels at its group velocity, the slope dω/dq, and in the lattice that slope falls as waves get shorter.
- Over a 241 × 241 grid of the whole range of q, the fastest group velocity was 1.06057, just under v_L, reached at long wavelength.
- So the first signal of any push travels at v_L, the lattice's own "c".
- In a 1D chain likewise, the fastest group velocity is a√(k/m), at long wavelength: its waves have ω = 2√(k/m)·|sin(qa/2)|, so the group velocity a√(k/m)·cos(qa/2) is largest as q → 0.

**The highest frequency,** which caps the time step: √6 · √(k/m) ≈ 2.449, at the edge of the zone (q = (π, π/√3)/a), found on a 301 × 301 grid.
- Velocity Verlet is stable only while ω·dt < 2 for every mode (checked: the integrator step's scan found the limit 2/ω, [INTEGRATOR.md](INTEGRATOR.md)), so dt < 0.82 √(m/k).
- The brief's dt ≤ 0.05 gives ω·dt ≈ 0.12, so accuracy sets the step, not stability.
- The finite strip's highest frequency was not checked.

## A thin strip: stretching, and bending

The rod is a strip about 40 particles long and 6 rows thick, with free edges.

**Stretching along it** travels at the bar speed √(E/ρ), not v_L: the free sides bulge, which makes the strip softer than bulk.
- √(E/ρ) = √((2k/√3) · (√3a²/2m)) = a√(k/m) = 1, the same speed as a 1D chain.
- That holds for waves much longer than the strip's thickness *(the thin-bar limit, from memory; the strip's first stretching mode matches it to 1.3 %, below)*.

**Bending** is the beam's wobble. For a thin beam (Euler–Bernoulli theory, *from memory*; the strip's first bending mode matches it to 9 %, below), the frequency grows as the square of the wavenumber:
```
ω = v_bar · (h/√12) · q²        h = the strip's thickness
```
- So there is no single speed. A long bending wave is slow, and its group velocity 2·v_bar·(h/√12)·q grows with q.
- For short waves (Timoshenko's theory, *from memory*) it levels off near the shear speed.
- A sideways push sends mostly bending, and only a faint front at v_L.

**The 40 × 6 strip, computed** (all modes of the free strip, its 3 rigid motions dropped; h = 6 · (√3/2)a, the rows' share of area):

| Mode | Lattice | Beam formula | Gap |
|---|---|---|---|
| First bending | 0.01955 | 0.02151 (Euler–Bernoulli, free ends) | 9 % |
| First stretching | 0.07846 | 0.07953 (π·v_bar / length, length 39.5) | 1.3 % |

- The gaps are expected: the strip is only about 7.6 times longer than thick, so shear softens bending, and its edges are ragged.
- Not checked further: neither formula is used as a prediction yet.

**The time scales, side by side** (40 × 6 strip, in units of √(m/k)):
- A pressure wave crosses it in 39.5 / 1.061 ≈ 37.
- A stretch wave crosses it in about 39.5.
- A shear wave crosses it in about 65.
- The first bending wobble's period is 2π / 0.01955 ≈ 321, about 9 crossing times of the pressure wave.

## What this means for the simulations

Claude's reading. The user chose both times, each against its own prediction (Dec 6 2026, recorded in `METHOD.md`): arrival at v_L, spin-up through bending.

- **Simulation 3's slope survives either way.** With the shape fixed, every speed and frequency above is a pure number times a√(k/m). So the spin-up time scales as 1 / v_s with slope −1, whichever wave sets it; only the prefactor changes.
- **"Arrival" in simulation 2 needs a definition.** The first motion at the far end comes at v_L but is tiny. Most of the sideways push arrives later and spread out, as bending. Choices: the first motion above a threshold (v_L), or the time the far end's turning peaks (bending).
- **The spin-up time for a long thin rod** is likely set by bending, several crossing times long, not by size / v_L.
- **Simulation 7's bound** uses "the fastest wave" in its causal route ([MINIMUM_STRAIN.md](MINIMUM_STRAIN.md)): that is v_L = √(9/8). Its contact route uses shear: v_T = √(3/8).
