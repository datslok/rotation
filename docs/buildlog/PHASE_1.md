# Build log, phase 1: Research and the derivation

Part of [BUILDLOG.md](../BUILDLOG.md).

### `docs-review-phase1` (Dec 6 2026)

- The phase closed: marked done, phase 2 current in the roadmap and CLAUDE.md.
- Eleven claims marked *(from memory)* went through. Seven were checked since by later steps and now say so: Verlet's stability limit, the 1D chain's fastest wave (now derived in a line), the thin-bar and Euler–Bernoulli formulas, a free bar's lowest mode, the step-wave strain, (v_L / v_T)² = 3, the name stiffness-proportional damping. Maxwell's count was checked by the rigidity matrices; the paper is still unread.
- Four remain unchecked and went under "Still open" in `docs/THEORY.md`, none behind a prediction yet; the lattice's tail before the front is to be checked before simulation 7.
- The visible-runs architecture file's list of planted bugs moved here, to that branch's entry: history, not how the code works.
- The report's warnings: the same three style-example names as phase 0, kept; a decision's date in the working rule, kept, as the docs rule asks for it.

### `derivation` (Dec 6 2026)

- The brief's five steps rewritten in `docs/THEORY.md` as eight, each with its source in phase 1's research: momentum, angular momentum, the wave, settling, the rigid end state, ω = J·d / I, τ = Iα, the minimum strain.
- Found while writing: the final ω uses the settled shape's I, larger than at rest by about (ωR / v)², so pushes stay small or I is measured settled. The brief's (T / t_force)² follows from the lag behind rigid motion, αT², with T the bending time.
- The user chose, as Claude recommended: arrival at v_L and spin-up (ω first reaching J·d / I) through bending, each against its own prediction; `out/` git-ignored, with README figures written to `docs/figures/`.
- Breaking bonds and simulation 7's bound and push stay open for phase 6, chosen with that simulation in view.
- The spin-up's fraction of the bending period is not derived yet; it goes first in simulation 2's step.

### `damping-strength` (Dec 6 2026)

- Derived in `docs/research/DAMPING.md`: bond dashpots make a Kelvin–Voigt solid; only wavelengths above π·c·v travel, and a front spreads as √(c·v·x). Each crossing damps the slowest wobble by about (σ/L)²·(ω₀L/v)², so a sharp front means slow settling for any body.
- Checked by a scratch script, not kept, computing each mode's response exactly (linear, no time step), in 7 s. The 40 × 6 rod's slowest wobble came out at 0.01955, as in `triangular-lattice`.
- The wobble fell to 1e-3 of the kick's energy at t = 13 998 for c = 0.5, 162 for c = 50. The pulse kept a front at c = 0.5 and 2, lost it from c = 5, and was an even squeeze at 20 and 50.
- Squatter bodies (24 × 10 to 16 × 15) narrowed the gap between the c needed to settle and the c that keeps the front, but never closed it.
- A one-number pulse width (the spread of strain²) was tried and dropped: the undamped ringing and the rod's ends spoil it.
- The user chose c by each simulation's purpose (0.5 for the wave, 50 to settle) and "settled" at wobble energy below 1e-6 of the energy put in, both as Claude recommended (`docs/THEORY.md`).

### `verlet-dashpots` (Dec 6 2026)

- Derived in `docs/research/INTEGRATOR.md`: a kick along a bond and a straight drift each keep L, so any scheme built of them keeps it exactly, dashpots included. Measured |ΔL| ≤ 3 · 10⁻¹⁴ in every stable run.
- Three schemes compared on a 20 × 4 strip: A (Groot–Warren, λ = ½) first order, B (solved exactly) and C (Shardlow's splitting, each bond exact) second order.
- Dashpots along bonds damp each mode as c·ω², so damping the rod's bending wobble needs c near 50. There, A needs dt < 0.0066, and its blow-ups at c = 10 and 50 fell where the single-mode limit said. B and C stayed stable.
- The integrator's choice went to the user, with C recommended; they chose C the same day (`integrator-choice`, recorded in `docs/THEORY.md`).
- The first comparison, on a 40 × 6 strip with B's dense solve, took minutes, so it was stopped and rerun smaller. The user's rule since: runs take seconds, minutes only when strictly needed (`.claude/rules/working.md`). A visible progress window went on the roadmap (`visible-runs`).

### `triangular-lattice` (Dec 6 2026)

- Derived in `docs/research/LATTICE.md`: rigid by counting (Maxwell, Laman, Henneberg's moves), λ = μ = √3k/4 from the spring energy, v_T = √(3/8), v_L = √(9/8), bar speed 1, in units of a√(k/m). The constants match Audoly et al. (2025), eq. (4.2).
- Checked by a scratch numpy script, not kept: the speeds equal in seven directions to six digits; the fastest group velocity anywhere 1.06057, under v_L; the highest frequency √6.
- Rigidity matrices of 40 × 6 patches: triangular 3 zero modes (rigid), square 46 (43 floppy).
- The 40 × 6 strip's first bending mode is 0.01955 against 0.02151 from beam theory (9 %), its stretching 0.07846 against 0.07953. Its bending period, about 321, is about 9 pressure-wave crossings, so a sideways push spins the rod up through bending, not at v_L. Which speed counts went under "Still open" for the user.
- The Audoly PDF came back from the fetch as raw bytes; `pdftotext` (with Git's MSYS tools) read it.

### `minimum-strain` (Dec 6 2026)

- Three routes to the bound, in `docs/research/MINIMUM_STRAIN.md`: causality and momentum (the brief's ½, strict in 1D), the wave (Δv / v), the contact (a(t)ℓ / v², every instant, Reid's acceleration stress).
- Found: the bound needs the push through the surface; a torque on every particle spins a body up unstrained, which is why Grøn's strain had no α in it. A one-particle push makes the peak grow as αR³, not αR².
- A throwaway 1D chain (100 and 400 particles) matched routes B and C to 0.2 % and route A as a bound, twice loose; a step force rang to 1.27–1.50 times the continuum peak, a lattice effect, so simulation 7 needs smooth pushes.
- Korn's inequality, which the causal route needs in 2D, holds only for the mean square, and no constant for a disc was found.
- Found on the way: numpy is in the user's own site-packages, which `python -I` switches off, so the project's `-I` rule will break the first simulation; raised with the user.

### `sources-checked` (Dec 6 2026)

- Three parallel searches (Trachenko et al., the causal limit, measured sound speeds), then the key quotes checked on their own pages. Notes in `docs/research/SOUND_SPEED.md`.
- Trachenko's 36 km/s is approximate by the authors' own words ("may affect the numerical factor"), leaves pressure out, and their metallic hydrogen exceeds it above about 600 GPa: a scale, not the law the brief's wording suggested.
- v_s ≤ c is a requirement on matter models, not a theorem from the energy conditions; what is strict is the signal front. Simulation 7's argument needs only the front.
- Open for the derivation: shear (12.8 km/s in diamond) or compression (17.5–18.3) as the crossing speed.

### `prior-work-elastic` (Dec 6 2026)

- Cavalleri 1968, McCrea 1971 and Dewan & Beran 1959 read in full from the user's library copies: each treats the body as a material and each sets the spin-up aside on purpose, so none holds a bound in α.
- A point for the derivation: McCrea finds no material whose shear and torsion waves all travel at c, so the waves carrying a spin-up are slower than c, which only raises a bound written with c.

### `prior-work-gron` (Dec 6 2026)

- Grøn 1979 read in full from the user's library copy: its stresses are "independent of the angular acceleration", its program imposed from outside, so it holds no bound in α. The gap `prior-work` left is closed.
- Its dynamical leads (Clark 1947, Cavalleri 1968, McCrea 1971) went on the note's reading list.

### `prior-work` (Dec 6 2026)

- Four parallel searches, then the key quotes checked on their own pages: Giulini (Herglotz–Noether), Pascual-Sánchez et al., Rizzi & Ruggiero, Natário, Medina, Reid's abstract. Notes in `docs/research/PRIOR_WORK.md`.
- Grøn 1979 is paywalled: read only through fragments and two citing papers. Its program is imposed from outside, so it holds no causal bound as far as those show. Toller 1990's abstract was not reached.
- Found: the Newtonian twin's scaling αR² / v_s² is quasi-static elasticity (Reid 1972), so simulation 7's interest moves to its prefactor and the relativistic step v_s ≤ c.
- A correction to the brief: the rigid rod's limit c² / L is on the front's acceleration, not the rear's.
