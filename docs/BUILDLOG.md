# Build log

When each roadmap item was built, why, what was measured, and what was tried and dropped, grouped by phase. At most 10 bullets a branch; when this file passes 30 KB, a finished phase moves to a part of its own in `docs/buildlog/`, listed here.

---

## Phase 8: The relativistic limit (research started early)

### `relativity-research` (Dec 6 2026)

- Started during phase 3 at the user's choice: the part they most want to see is a non-rigid body turning and a rigid one not.
- Found: relativity's rigid solid is elastic, its longitudinal sound at c (Natário 2019); linearised, relativistic elasticity is Navier–Cauchy (its Eq. 76), so our lattice with v_L = c is the most rigid body relativity allows, to first order. A rigid body refusing to turn can't be simulated: Herglotz–Noether says no such motion exists.
- Dropped: particles with light-delayed springs, which lose energy without a field (Clark, Franklin & Mann 2012); a full nonlinear relativistic solver, a research code, not seconds-cheap.

## Phase 5: When τ = Iα holds, and the wrong force law (simulation 6 started early)

### `three-universes` (Dec 6 2026)

- The user asked to see a non-rigid body turn and a rigid one not, inventing laws if need be; they chose three universes in one animation, the invented push shared evenly so only angular momentum breaks (`docs/THEORY.md`).
- Seen at t = 150: our rod bent and turning clockwise, L = −19.750; Newton's turned the same way, unbent, L = −19.750; the invented one slid up 0.6 spacings, unturned, L = −0.000, against the push's J·d = −19.750.
- The stepping loop moved from simulation 2 to `rotation/runs.py` (`run_frames`, now also keeping L), and the loader of scripts by path to `runs.load_simulation`, replacing two copies in the tests; simulation 6 takes simulation 2's constants and helpers through it.
- L in `run_frames` was added before its test, the wrong order; the test followed, and its plant was caught.
- Tests: 9 new. Plants caught, 6 of 6: L not kept, a frame off its time, Newton's body not sliding or turning the wrong way, the push copied whole, the push on one particle.

## Phase 3: The dumbbell and the rod

### `rod-animation` (Dec 6 2026)

- The user chose both animations ("one of each"): J = 0.01 magnified and J = 1 at true scale, recorded in `docs/THEORY.md`.
- The magnification is J_hard / J_small = 100, so a linear body would draw the same in both. They look almost the same (at t = 70 the shapes match, the colour scale 100 times larger): the hard push is less nonlinear than first warned, which the true-scale caption says by pointing at the comparison.
- New, tested: `vectors.rotate`, `measure.best_fit_turn` (the least-squares angle, weighted by mass), `output.magnified_positions` (slide and turn magnified as such, the deformation in the body's frame), `output.strain_colormap`. Plants caught 6 of 6, after a test for the weighting was added: the best-fit angle without the masses first passed, as a rigid turn and an even stretch give the same angle under any weights.
- The run takes about 1.5 minutes in the visible window, mostly drawing 662 frames. The animations stay out of `docs/figures/`: about 0.8 MB each per change in git, and GitHub's README can't play an `.mp4` from the repo; how the README shows them waits for its substep.
- Seen in the frames: the front at v_L leads a faint stretch; the bending bulge travels behind it; by t = 320 the rod has turned clockwise, the push's way.

### `spin-up-decision` (Dec 6 2026)

- The user chose B: the spin-up time is the last time the far end's ω is more than 10 % from J·d / I, predicted from the modes with the dashpots. THEORY's "Two times", step 3 of the derivation and the predictions table rewritten; the open item closed.
- Derived on the way: the dashpots' matrix is the springs' with c for k, so damping keeps every mode a mode, each decaying on its own.

### `spin-up-research` (Dec 6 2026)

- Deriving THEORY's "fixed fraction of the bending period" from the 40 × 6 rod's modes showed the far end's ω whipping at up to 30 times J·d / I, so "first reaches" is a crossing inside the whip: 0.136 of the bending period, fragile (the curve peaks at 0.999 just before), and moving with c. The definition is reopened for the user ([SPIN_UP](research/SPIN_UP.md)).
- Derived on the way: an end push gives the rigid motion 4m / M of its energy, 1.6 % for a corner; checked against the modes to 5 %.
- The settling time at c = 5 and 50 on the 40 × 6 rod, also planned before simulation 2, waits for the new definition, which may need it.

### `dumbbell-readme` (Dec 6 2026)

- The README's section on simulation 1, why first: L enters at the push; the far mass feels nothing at first; the spin is there at once, as the centre of mass moves; what wobbles is the spring breathing, so ω settles below the brief's J·d / I.
- The overview table's row now says the spin settles a little below J·d / I, where it said "settles at J·d / I"; the units are stated once for every section.
- The derived-and-measured table starts, one table for every simulation with a column naming it, as the roadmap's "a table in the README grows with each simulation" asks.

### `dumbbell-sim` (Dec 6 2026)

- `sims/01_dumbbell.py`: J = 0.1 on the right mass at t = 2, c = 0.1, dt = 0.01; settled at t = 76.45, in about 2 s.
- Measured against predicted: L 0.050000000000000003 against J·d the same, drifting 1.6e-14; final ω 0.09902213565, −0.978 % from the rest shape's 0.1 and +2.7e-6 from the settled shape's 0.09902187053; the far mass's force exactly 0 at the push, both laws to every digit printed at t − 2 = 0.01, 0.8 % low at 0.1, 21 % low at 1, where the bond has swung.
- The final ω's tolerance, 1e-5, was derived before the test used it: the breathing left at the settled line moves ω by at most 6.3e-6.
- The settled line, 1e-9, moved from `tests/test_checks.py` to `measure.SETTLED_FRACTION`, so the run and the test share it; the figures' colours and styles went into `rotation/output.py` for every simulation.
- Figures fixed after looking: the settings note sat on the x label (now the figure's own x label); the L prediction hid under the measured line (now on top, the measured line wider underneath); the direct labels crossed their lines.
- Two crashes of mine (`docs/MISTAKES.md`): the test's shared result named `run`, hiding unittest's method; ω printed to a cp1252 console.
- Tests: 4. Plants caught, 5 of 5: the far mass pushed, a global drag, ω from the rest shape's I, no wait before settled, a line never reached.

### `dumbbell-predict` (Dec 6 2026)

- New `rotation/predict.py`: J·d / I, the dumbbell's settled length and ω, the far mass's early force. J·d / I had two copies in the tests (`test_checks`, `test_measure`); both now call it.
- The settled length by Newton's method rather than the quartic's closed form, which is long and loses digits to cancellation.
- A first tolerance checked the force balance relative to the stretch, 0.005: a rounding of ℓ is worth 200 times more there, and it failed at 1.9e-14. Now checked against k ℓ (`docs/MISTAKES.md`).
- Tests: 8. Plants caught, 7 of 7: ω's sign, the reduced mass as one mass, L not squared, Newton stopping after one step, the settled ω from the rest length, the sideways force as t², the along force without its half.

### `dumbbell-plan` (Dec 6 2026)

- A scratch dumbbell (unit masses 1 apart, k = 1, dt = 0.01) showed ω = L / I already at J·d / I the instant of the push: nothing lies between the masses, and the centre of mass jumps by J/2. The brief's "ω wobbles, then settles at J·d / I" reads instead as the spring breathing, ω settling 0.98 % below at J = 0.1, 0.01 % at J = 0.01, as the spun dumbbell stretches.
- The far mass's sideways force matched k J³t³ / (2ℓ²) to every digit printed at t = 0.01 (5.0000e-10), within 1 % to t = 0.1; L drifted by 1e-14 over t = 150.
- The user chose the visible push and two ω lines (`docs/THEORY.md`); the roadmap item got its substeps.

## Phase 2: The shared core

### `docs-review-phase2` (Dec 6 2026)

- The phase closed: marked done, phase 3 current in the roadmap and CLAUDE.md.
- Stale claims fixed: THEORY's derivation still had "settled" at 1e-6 (now 1e-9, held for half the slowest period); the README still called 36 km/s a hard limit, which the sound-speed research had made an order-of-magnitude scale, with diamond's 18 km/s the fastest real sound.
- The core architecture doc described itself as growing through phase 2; a settle time measured in `brief-checks` left it, as this log already holds it.

### `brief-checks` (Dec 6 2026)

- `tests/test_checks.py`: the brief's last two checks, as the user chose to read them: the far end's ω within 0.1 % of J·d / I once settled, and halving dt changing the whole body's ω by less than 1e-6. Halving dt moved the far end's ω by 3.3e-4 at t = 120, too much for 1e-6, while it still wobbles.
- The first run never settled: the wobble energy, then the total minus the rigid kinetic energy, levelled off at 1.3e-6 of the push's energy (7.2e-7 pushing the other corner), the steady centrifugal stretch. The user chose the kinetic part alone, held below the line for half the slowest period.
- The second run settled at t = 66 with the far end 0.30 % off. A trace showed its error is about 2.7·√(wobble / rotation energy); the user chose a line of 1e-9 for every run. Now: settled at t = 165 in 1.2 s, the far end 5.7e-5 off, the whole body −3.6e-5 (its I grew with the stretch).
- `rotation/modes.py`: the slowest wobble's period from the stiffness matrix; the 40 × 6 rod's matches the research's 0.01955. `measure.wobble_energy` lost its spring term; `measure.time_below_line` is the settled clock.
- Seen on the way: on the 8 × 4 rod, c = 5 crossed the old line sooner than c = 50 (t = 47 against 120), strong damping making the wobble creep out. To time on the 40 × 6 rod before simulation 2.
- Tests: 2 checks (5.6 s), 3 modes, 3 more in `tests/test_measure.py`. Plants caught: the push losing a factor 2, the dashpots off (fails at t = 400, not a hang), the far end as the whole body, a single dip counting as settled, the wobble counting the rigid motion, the period from the second-slowest wobble.

### `output` (Dec 6 2026)

- `rotation/output.py`: CSVs with a name and unit per column, figures off screen, animations as `.mp4` with ffmpeg (found here, 9.0.2 from winget) or `.gif` through Pillow. README figures are copied to docs/figures/.
- Numbers in `%.17g`, not Python's shortest exact form: both read back exactly, but `%.17g` is what C's printf, and so Caracal, writes too.
- Every function takes its folders as arguments, so the tests write only into a temporary folder.
- Tests: 11, in 0.5 s. Plants caught: 6 digits in place of 17, the unit left out of the header, the fallback picking `.mp4`, no copy for the README, the figure left open.

### `measurements` (Dec 6 2026)

- `rotation/measure.py`: centre of mass, P, L and I about it, the best-fit slide and turn, and the energies (kinetic, spring, rigid, wobble). `lattice.last_columns` gives the far end's patch. The fit is in closed form, V = P / M and ω = L / I, checked against numpy's general least squares.
- `tests/helpers.py` is gone: the force and integrator tests now use `rotation/measure.py`, checked by hand values first, so each formula lives in one function.
- Changed from the plan: "with damping, the total energy never rises from step to step" was dropped before it was run. The measured energy of a Verlet step wobbles up and down even without damping, so weak damping can't stop it rising for a step. It became "a dashpot kick never raises the kinetic energy", the part that is exact.
- Tests: 10, in 0.3 s. Plants caught: I about the origin, ω as L / M, the rigid energy missing its ½, the patch taking the first columns.

### `spin-up-measure` (Dec 6 2026)

- Found while planning the measurements: the brief's best-fit ω, a least-squares fit of slide and turn to every velocity weighted by mass, is exactly L / I in 2D at every instant. So the spin-up time as first decided ("the measured ω first reaches J·d / I") would always be 0. A scratch run on the 40 × 6 rod confirmed it to every digit printed, with the far end still at rest.
- The user chose the far end's own ω, the same fit on the last 5 columns alone (`docs/THEORY.md`). Simulation 5's measure of ω is left for phase 5.

### `claim-wording` (Dec 6 2026)

- The claim "steady rotation needs no deformation" reworded in THEORY, the README and the roadmap's opening, as the user chose: steady rotation needs only a fixed stretch, growing as ω²; every change of rotation needs a deformation that travels. Why: the integrator's spin test showed a spinning body of springs must stretch. The brief, `project.md`, keeps the user's words.

### `integrator` (Dec 6 2026)

- `rotation/integrator.py`: the step of scheme C, the bond groups, the impulse; the outside force passed in at a step's two ends. `tests/helpers.py` now holds the momentum helpers the force tests had.
- The brief's "rigid stays rigid: no strain appears" can't hold for springs: a spinning body stretches. The user chose to test that the strain grows as ω² and stays under twice the steady stretch (`docs/THEORY.md`).
- Measured: L kept to 2e-15 (c = 0.5) and 6e-16 (c = 50) relative over 400 steps after a push. The 20 × 4 rod spun at ω = 0.01 reached a strain of 9.37e-3, 1.87 times the steady stretch of 5.0e-3; at ω/2 a quarter of that to 0.8 % (ratio 3.97).
- First run: three failures. Two were the tests' own: L about the origin divided by zero, as the pushed particle sat there; and the steady stretch used the rod's length as N − 1 spacings, where the derivation for a row of N particles gives N (the measured 1.87 was then known; the derivation is in the test). The third was a finding: at c = 50 halving dt from 0.05 gave a ratio of 2.2, not 4. Second order appears only once c·dt is small (`docs/research/INTEGRATOR.md`), so the order test runs at c = 0.5 and 5.
- The groups: 6 for the 40 × 6 rod (120, 119, 117, 117, 78, 78 bonds), by first fit in the bonds' order.
- Tests: 11, in about 3.5 s. Plants caught: the second half not reversed (the order), a full dashpot step in each half (the exact decay, added for it), drag on velocities, the outside force at the start used twice, the springs not worked out again (only the spin test: the forces stay 0 and the particles drift), the impulse times the mass, groups checking one particle of a bond.

### `forces` (Dec 6 2026)

- `rotation/forces.py`: rest lengths, strain, Hooke springs along bonds, and the dashpot kick of the splitting scheme. `rotation/vectors.py`: the one 2D cross product. The user chose springs linear in length and one k for the whole body.
- The dashpot kick works on a group of bonds that share no particle, vectorised, and refuses any other group; making the groups waits for the integrator step. A Python loop over the rod's 629 bonds one by one would cost milliseconds a step (an estimate, not timed), too slow for runs of seconds.
- Tests: 14, in 0.15 s. Plants caught: a sideways piece on every spring force (caught by the torque, since it still adds to no force), the spring's sign flipped, damping as drag on velocities (4 failures, angular momentum among them), the kick's impulse on one end only, and one Euler step in place of the exact factor.

### `lattices` (Dec 6 2026)

- `rotation/lattice.py`: `dumbbell(length)` and `triangular_rod(n_along, n_across)`, returning positions, masses and bonds as index pairs. Bonds are built by construction rather than found by distance, so their order is fixed and the code has no search to port.
- Positions aren't centred: particle 0 sits at the origin, and the measurements step will find the centre of mass.
- Tests: 10, in under a tenth of a second. The 40 × 6 rod gives 240 particles, 629 bonds, all of length 1, and 3 zero modes, matching the count in `docs/research/LATTICE.md`.
- Plants caught: every upper-right diagonal dropped (4 failures, the zero modes among them), the odd rows shifted the wrong way (lengths, positions, the distance cross-check), the dumbbell's length ignored.
- One planted bond missing was caught by the counts and the cross-check, but not by the zero modes. That is right: the strip has 629 bonds against the 477 needed (2N − 3), so it stays rigid without one. The plan had predicted 4 zero modes for it.

### `visible-runs` (Dec 6 2026)

- The user asked to see what runs, as in their other projects' tests, after a scratch check ran minutes with nothing to watch. `tools/visible_run.py` opens a window of its own, below normal and without taking the keyboard, and runs any script there with a progress bar.
- In Python, not PowerShell like Caracal's visible tests script: no quoting through `Start-Process`, the timeout enforced by the launcher itself, and its inside testable without opening a window.
- The bar, `rotation/progress.py`, is shared by the suite (a line per test) and the simulations (a line a second). It shows only when the window's variable is set and goes to stderr, so Claude's own runs and the logs stay as they were.
- `rotation/` starts here, with the bar alone; the physics joins it in the next phase-2 steps.
- Tests: progress 9, the launcher 8, the runner 2 more. Ten plants caught (the once-a-second test reversed, the last line not forced, the time left from the total, the window variable read loosely, the counter not advancing, the final line dropped, the timeout's note or the console copy dropped, the priority flag dropped, buffered output); one missed at first (the last line not forced) until the test's last report came too soon after the one before.
- The plant script crashed on a relative forward-slash path to Python and left a plant in place, restored from its backup; both in `docs/MISTAKES.md`.
- Run for real: the whole suite in the window, its log back in Claude's shell. Whether it opened without taking the focus is for the user to see; the flag is tested, Windows' behaviour isn't.

### `project-venv` (Dec 6 2026)

- This PC's numpy lives in the user's own site-packages, which `python -I` hides, so the first simulation would have failed. The user chose a project `.venv` over installing into the main Python, for pinned versions (rule 10) and nothing shared.
- Pinned: numpy 2.5.5, matplotlib 3.11.2 and their nine dependencies, on Python 3.13. Simulations, `tests/` and the suite's runner use `.venv/Scripts/python`; the tools stay on plain `python`, as they need only the standard library and run before a `.venv` exists.
- The docs check now lets docs name `.venv/` paths that don't exist, as it does `out/`. The hooks' tests gained `.venv` cases. Plant caught: dropping the folder-stripping from a program's name failed three hook tests.

## Phase 1: Research and the derivation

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

## Phase 0: Setup

### `docs-review-phase0` (Dec 6 2026)

- The phase closed: marked done, phase 1 current in the roadmap and CLAUDE.md. Nothing stale found; the one claim *(from memory)*, on Verlet with dashpots, is under "Still open" in `docs/THEORY.md`.
- The report's three warnings are example names in the rules (`bond_strain`, a test's name, `assertAlmostEqual`), kept as style examples. Claude's memory for the project was empty.
- A duplicate cut: Caracal's phase numbers lived in `CLAUDE.local.md` as well as the roadmap; the roadmap keeps them.

### `brief-sim7` (Dec 6 2026)

- The user's updated brief adds simulation 7, the least a body must bend to start turning, and a "What's known and what might be new" section. Simulation 7 got its own phase (6) before the write-up; the later phases moved down by one.
- Phase 1 now opens by reading the prior work, and derives the minimum-strain argument. Breaking bonds wait under "Still open" in `docs/THEORY.md` for the user's choice, as they change the model.
- The user's rule against presenting anything as a discovery before reading the sources went into `docs/THEORY.md` and `.claude/rules/physics.md`.

### `repo-setup` (Dec 6 2026)

- The workflow copied from Caracal and ClowderOS: CLAUDE.md in their sections, the docs rules, the skills, git's personal check, the docs check and Claude Code's hooks, so this project works the same way from the first commit.
- The docs check lost what only C++ needs: the include layers, the OS-clock scan, Caracal's cheat sheet and lessons. Its folders are now `rotation/`, `sims/`, `tests/`, `tools/`; `out/` is generated output.
- The hooks lost the forbidden compiler flags, clang-format and Caracal's run tag. Low priority now means a Python run of `sims/` or `tests/` (or `-m unittest`) needs `nice`; the suite's runner lowers its own.
- A quoted script path read as empty, since the hooks mask quoted text in a command's words: the Python target is read from the command's text instead, past `timeout` and `nice`.
- New: `tools/run_tests.py`, the suite in one Python process, discovering each test folder on its own and running the docs check last. Caracal's `visible_tests.ps1` was not ported: there's no build to show progress for.
- `docs/research/` may be named before its first file, as `docs/buildlog/` may: the rules point to it from the start.
- Tests: the docs check 47, the personal check 17, the hooks 48, the runner 4. Plants caught: a code folder left out of coverage, `out/` read as a repo path, research not planned, `sims/` not heavy, the target read from masked words, the runner forgetting an early failure, every email passing. Missed: dropping the hook's `-c` case, which no test could see; it let `python -c` run a simulation at normal priority, so it was removed, with a test of that case.
