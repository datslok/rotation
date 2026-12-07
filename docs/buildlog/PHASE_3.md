# Build log, phase 3: The dumbbell and the rod

Part of [BUILDLOG.md](../BUILDLOG.md).

### `docs-review-phase3` (Dec 7 2026)

- The phase closed: marked done, phase 4 current in the roadmap and CLAUDE.md; the roadmap's substeps folded into their steps.
- A gap found: THEORY's prediction for the far half's settled share of L had never been measured settled. The settling run now does: 24.682 %, 24.684 % predicted.
- Fixed: THEORY's "first moves after L / v_L", as a faint tail runs ahead; the reason the splitting fails at c = 50 marked as a reading, not derived. Solving strong dashpots together is now in the physics rule, so the next simulations use it.
- Moved for size: this log's phase 2, and the core's tests (`docs/architecture/core-tests.md`).
- Simulation 1 rerun: its README figures came out byte for byte the same.

### `rod-readme` (Dec 7 2026)

- Simulation 2's README section: the animation as a `.gif`, the far half's late share, the far end's settling, six table rows.
- Sizes tried: 800 pixels wide at 10 frames a second 2.4 MB, at 15 3.3 MB, 1000 wide 5.2 MB; 800 at 12.5 gives 2.9 MB.
- Tests: 1 new, seen to fail while `for_readme` copied the `.mp4`, which GitHub can't play.

### `rod-settling` (Dec 7 2026)

- One run timed first, as planned, and checked against the modes: at c = 50 the splitting spun the rod up at t = 668.5, not 356.5. Halving dt gave 377.5, so the step was wrong, not the physics. The research had said the path was less accurate there, not by how much.
- The user chose solving the dashpots together over a ten times smaller step (`docs/research/INTEGRATOR.md`, scheme D). Changing c doesn't help: weaker dashpots allow a larger step but settle later by the same factor.
- Simulation 2's settling, three figures: predicted and simulated agree (`docs/architecture/simulations.md`).
- The 8 × 4 rod's settling times in THEORY were the splitting's; remeasured, noted there. Its settled ω stands.
- Tests: 13 new. Plants caught, 13 of 13, among them a kick off the bond's line, a global drag, the half step's matrix made for a whole one, and the old splitting at c = 50.

### `switching-dashpots` (Dec 7 2026)

- The user didn't like the split animation without dashpots, and had it drawn with their own idea: dashpots that stay off until their spring has strained enough (`docs/SHOWING.md`). Claude had advised against it; it looks best of the three.
- Tests: 4 new. Plants caught, 3 of 3: a dashpot that switches off again, only stretching counted, and the marks read in the wrong order, missed until a test repeated a step by hand.

### `sharp-front` (Dec 7 2026)

- The user asked why the rod was blue ahead of the sound front. The dashpots, mostly: the split animation is now drawn without them, and `docs/SHOWING.md` says what the front is and isn't.
- Found: the stretching wave's faintness was largely the dashpots' doing; its colours need 5 times the sensitivity, not 50. Its speed is still measured at c = 0.5 (1.002).
- The README's far end "doesn't know anything has happened" became "has barely felt a thing".

### `late-turning` (Dec 7 2026)

- The user asked whether angular momentum travels slower than sound. Measured on angular momentum itself: the far half has its rigid share at 2.02 sound crossings, four times later than sound passes the middle (`docs/architecture/simulations.md`).
- The arrival, predicted at 1 crossing: 0.804 to 1.265 without dashpots, by threshold; 0.592 to 1.501 with them.
- Simulation 2's labels named for the reader, at the user's request: sound front, sound crossings, millionths.
- `runs.run_frames` keeps velocities too; new `measure.angular_momentum_about`, `predict.rigid_velocities_after_impulse`.
- Tests: 3 new. Plants caught, 3 of 3: the velocities a frame's positions, the point ignored, the turn's sign.

### `two-panels-only` (Dec 7 2026)

- The one-rod animation, blue and orange, removed with its code and 2 tests: the user found it hard to see and prefers stretching and bending apart.

### `stretch-and-bend` (Dec 7 2026)

- The user's idea, from a chat with another agent: the early signal and the big wave in different colours. Split as stretching and bending instead of area and shear (`docs/SHOWING.md`).
- Measured: the stretching wave at speed 1.002, 1 predicted (the bar speed); at x = 20 it peaks at t = 22.5, bending at 44.5 and 28 times larger.
- Found: the first tremor is a faint squeeze that arrives before v_L's time, as the dashpots smear the front; the arrival time's threshold is open again (`docs/THEORY.md`). Claude had first read the leading edge as bending, from a frame where the squeeze was too faint to see.
- The panel drawing moved from simulation 6 to `rotation/panels.py`; the older stills of simulations 2 and 6 came out byte for byte the same.
- The user then asked for both waves in the same rod, in different colours: a second animation, blue and orange.
- Tests: 4 new. Plants caught, 5 of 5: the rows not lined up, the slanted bonds read too, heights from the bottom row, the tints averaged instead of multiplied, a strength past 1 not cut off.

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
