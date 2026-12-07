# Build log

When each roadmap item was built, why, what was measured, and what was tried and dropped, grouped by phase. At most 10 bullets a branch; when this file passes 30 KB, a finished phase moves to a part of its own in `docs/buildlog/`, listed here.

---

## Phase 8: The relativistic limit (research started early)

### `relativity-research` (Dec 6 2026)

- Started during phase 3 at the user's choice: the part they most want to see is a non-rigid body turning and a rigid one not.
- Found: relativity's rigid solid is elastic, its longitudinal sound at c (Natário 2019); linearised, relativistic elasticity is Navier–Cauchy (its Eq. 76), so our lattice with v_L = c is the most rigid body relativity allows, to first order. A rigid body refusing to turn can't be simulated: Herglotz–Noether says no such motion exists.
- Dropped: particles with light-delayed springs, which lose energy without a field (Clark, Franklin & Mann 2012); a full nonlinear relativistic solver, a research code, not seconds-cheap.

## Phase 6: The least a body must bend to start turning

### `wheel-strain` (Dec 7 2026)

- Claude recommended measuring with no dashpots; the user doubted it, as none had looked bad in simulation 2. Drawn side by side, a sudden push without them was all spikes, so they chose weak ones (`docs/SHOWING.md`).
- Measured: inside the wheel the bend is 0.1257 αr² / v_T², ⅛ predicted; a gentle push's largest stretch within 0.12 % of the exact solution at four sizes (`docs/architecture/simulations.md`).
- The brief's line lies between: a sudden push without dashpots passes it, a gentle one stays below. The roadmap's "every run above the predicted line" became "measured against both lines", as small wheels fall below the smooth one.
- Tests: 10 new. Plants caught, 8 of 8: the push growing too fast, not turning along, the turn's speed forgotten, the wrong sound speed twice, a ring's I, the bend without its √2, a global drag.

### `wheel` (Dec 7 2026)

- The wheel, its rim's even push and the strain a slow spin-up needs, solved without time steps. A simulated slow push on a wheel of radius 5 gives every bond's strain to within 1e-4 of the largest.
- The push turns with the wheel as a function of time, so `run_frames` didn't change; taking it from the particles' own positions at each step was left out, as L gives the real torque anyway.
- `predict.steady_spin_forces` now shares the new solver, in place of least squares, which would be slow at 931 particles.
- Tests: 13 new. Plants caught, 9 of 9: points on the radius left out, a family of diagonals missing, part of the rim missed, the push backwards, growing with distance or about the origin, the turning's own force left out, the wrong sound speed, pulls with the wrong sign. The turning's force was missed until the test got unequal masses, and the rim's own test was blind until it got a second radius.

### `minimum-strain-plan` (Dec 7 2026)

- The user chose a wheel pushed evenly round its rim (`docs/SHOWING.md`).
- The user chose to test the causal bound too, on a row pushed lengthwise, as it is strict only there.
- The user chose bonds that really break, at 0.1 % stretch (`docs/THEORY.md`).
- Checked before building: lattice wheels of R = 5 to 16 strain by 0.67 to 1.05 of the smooth disc's ⅓ αR², so small ones fall below its floor (`docs/research/MINIMUM_STRAIN.md`).
- Found while planning: on that wheel the brief's line, αR² / 2v_L² = 4/9 αR², lies above the strain a slow push needs, ⅓ αR², so it can't be the floor there (`docs/research/MINIMUM_STRAIN.md`, "The wheel").

### `slow-run-hook` (Dec 7 2026)

- Simulation 5 takes 3 min 11 s and should ask the user first, but the list of slow scripts was empty, and the check didn't look inside `tools/visible_run.py`, where long runs go (`docs/architecture/hooks.md`, "Slow runs").
- Tests: 2 new, replacing the empty list's; the first seen to fail before the check read the window's script. Plants caught, 3 of 3: the window not read, its `--timeout` value taken for the script, any word naming the script counted.

## Phase 5: When τ = Iα holds, and the wrong force law (simulation 6 started early)

### `docs-review-phase5` (Dec 7 2026)

- The phase closed: marked done, phase 6 current in the roadmap and CLAUDE.md; the roadmap's substeps folded into their steps.
- A gap found: the README's table had no row for the even split's lost L; added from simulation 6's CSV, at most 1.9e-15 where J·d is −0.1975. THEORY's prediction still named the brief's "copy the force", which the user had replaced with an even share.
- Fixed: the roadmap had the user choosing the breaking bonds in phase 1, where THEORY leaves them to phase 6; phase 6 now opens with that plan.
- Moved in `docs/architecture/`: the switching dashpots to the runs' section, `tests/test_runs.py`'s list to `core-tests.md`.
- Rerun, as `rotation/runs.py` had changed: simulation 1, and simulation 2's settling and arrival, their README figures byte for byte the same. Simulations 5 and 6 (sideways) checked against their CSVs. The animations weren't rerun: `rotation/panels.py` draws stacked panels as before, by reading the change.

### `sideways-law` (Dec 7 2026)

- Simulation 6's extra experiment, the user's go: the even split is instant and blind to direction at once, so a law that breaks only the direction (`docs/SHOWING.md`).
- The choice offered in terms of laws and dampers didn't get across; two people circling on a rope did, and is on the page.
- Checked first, from the slow modes: the estimate of a rod turning as one holds although the rod still bends. At strength 0.5 (time constant 103) L is 41.8 % at t = 100 against 38.0 %; at 0.2, 71.0 % against 67.9 %.
- Measured at 0.2: 1.39 % of L left at t = 1100, 1.42 % estimated; momentum kept to 2.7e-15; turned 8.9° as drawn, the real rod 38.3°.
- Tests: 5 new. Plants caught, 5 of 5: the damper along the bond, the rate doubled, a global drag, a group of bonds left out, the wrong particle pushed.

### `slow-and-fast` (Dec 7 2026)

- Simulation 5, as planned: smooth pushes' slope −2.069 from 3 to 10 bends, the modes' −2.069 there and −2.002 from 10 to 100; switched ones' −0.999 against −1.000.
- Found: below about 2 bends the switched push has the smaller error, perhaps as the smooth one packs its force into the middle of its time (a reading, not checked).
- Foreseen in the plan: on the 10-bend push the rod turns half a degree while pushed, which moves the lever arm by up to 0.2 %, against an error of 0.37 %. So Newton's spin uses each moment's torque.
- The run took 3 min 11 s, where the plan said a minute and a half for the pushes alone.
- Figures fixed after looking: an error printed as 1.2e+02 %, a legend on a curve, the animation's panels put side by side.
- Tests: 6 new. Plants caught, 9 of 9: the force a step late, its clock restarted each frame, a global drag, the switched push's last moment counted whole, the smooth push half as strong, the modes' push missing a term, never ending or at half the damping, and the whole rod taken as the far end.

### `slow-fast-plan` (Dec 7 2026)

- The user chose what simulation 5 calls the error: the far end's ω against Newton's (`docs/METHOD.md`).
- The push's shape, from the modes (a scratch check, no time step), the largest error for a corner push lasting 1, 10 and 100 slowest bending periods (321.4). Smooth (sin²): 138 %, 0.41 %, 0.0037 % at c = 0.5; 40 %, 0.37 %, 0.0037 % at c = 50. Switched on and off: 89 %, 8.9 %, 0.89 %; 22 %, 2.2 %, 0.22 %. So the slope of 2 needs a force that changes slowly, not just one that lasts long; a switched one gives 1.
- The user chose both shapes, each with its own line (`docs/SHOWING.md`).
- Half a sine wave gives the smooth push's slope too: 91 %, 0.64 %, 0.0065 % at c = 0.5; 30 %, 0.35 %, 0.0035 % at c = 50.

### `why-L-is-kept` (Dec 7 2026)

- The user asked whether Newton adds angular momentum out of nothing, and chose two wordings of the answer, quoted in `docs/LIMIT.md`: the rigid body assumes L is kept; the three laws don't hold it, the forces do.
- Corrected while writing: Claude had said the symmetry of space alone forces forces along the line. A pair pushing sideways has that symmetry too; it also takes a force that comes from an energy.

### `stiffer-to-newton` (Dec 7 2026)

- The user asked why Newton's limit keeps L when a push shared at once doesn't, and wanted the difference made very clear: `docs/LIMIT.md`, a README section, and a second animation for simulation 6.
- Measured: L = −0.1975 at k = 1 and k = 100, as J·d; the bend at matching moments 9.996 to 10.010 times smaller, 10 predicted. The largest bends in the frames gave 10.83 first: the stiff rod's peak falls between frames.
- Corrected: the README said simulation 6's rule "creates angular momentum out of nothing"; about the centre of mass it makes the push's vanish.
- `animate` in `sims/06_wrong_force.py` split into `animate_panels`, shared by both animations; the three universes' four stills came out byte for byte the same.
- Tests: 4 new. Plants caught, 5 of 5: the dashpots not scaled, the clock scaled by k, a global drag, the deformation turned the wrong way, and left in the outside frame.

### `fully-rigid-name` (Dec 6 2026)

- The user named simulation 6's invented law "fully rigid relativity". The panel keeps "invented law, push felt everywhere at once" beside it, as real relativity forbids that push (`docs/SHOWING.md`).

### `universe-forces` (Dec 6 2026)

- The user chose Q: the colour stays strain, with push arrows and each panel's largest spring force (`docs/SHOWING.md`). At t = 150: ours 0.01994, Newton's steady 0.00007 after an infinite instant, the invented law's 0.
- Corrected: the invented law was labelled "rigid and causal", but its push crosses the body in no time; and L kept doesn't by itself rule out rigid bodies, as Newton's panel shows. It takes the speed limit.
- New: `predict.steady_spin_forces`, 3 tests. Plants caught, 4 of 4: ω not squared, the sign, the stretch for the force, and offsets from the origin, missed until the test got unequal masses.

### `three-universes` (Dec 6 2026)

- The user asked to see a non-rigid body turn and a rigid one not, inventing laws if need be; they chose three universes in one animation, the invented push shared evenly so only angular momentum breaks (`docs/THEORY.md`).
- Seen at t = 150: our rod bent and turning clockwise, L = −19.750; Newton's turned the same way, unbent, L = −19.750; the invented one slid up 0.6 spacings, unturned, L = −0.000, against the push's J·d = −19.750.
- The stepping loop moved from simulation 2 to `rotation/runs.py` (`run_frames`, now also keeping L), and the loader of scripts by path to `runs.load_simulation`, replacing two copies in the tests; simulation 6 takes simulation 2's constants and helpers through it.
- L in `run_frames` was added before its test, the wrong order; the test followed, and its plant was caught.
- Tests: 9 new. Plants caught, 6 of 6: L not kept, a frame off its time, Newton's body not sliding or turning the wrong way, the push copied whole, the push on one particle.

## Phase 4: The limit

### `docs-review-phase4` (Dec 7 2026)

- The phase closed: marked done, phase 5 current in the roadmap and CLAUDE.md; the roadmap's substeps folded into their steps.
- `docs/THEORY.md` was at 19.7 KB of 20: its eight decisions on stepping, damping and measuring moved word for word to `docs/METHOD.md`, and the references to them with it.
- A gap found: three predictions the README reports weren't in THEORY's table (the slide J / M, the energy left as rigid motion, the stiffness scaling); added.
- Fixed: `docs/research/DAMPING.md` still gave the settled line as 1e-6, and `docs/research/LATTICE.md` called the two times open and simulation 3's slope free of the dashpots; simulation 3's page said 0.05 % where the largest difference is 0.055 %.
- Rerun: simulation 1 and simulation 2's settling and arrival, their README figures byte for byte the same; simulations 3 and 4 checked against their CSVs.

### `where-you-push` (Dec 7 2026)

- Simulation 4, as planned: both ends on J·d / I for six pushes, at most 0.0056 spacings of lever arm off, and every rod sliding at J / M.
- The first report fitted the mean of the two ends and got a slope of 1.000000: their errors are opposite, so the mean hid them. Each end now has its own, 1.00011 and 0.99989.
- Tests: 7 new. Plants caught, 6 of 6: the shares swapped, the whole push given twice, the spin read early, the push 1 % too hard, a global drag, and the wrong columns as the ends, missed until a test named them.

### `scratch-run-hook` (Dec 7 2026)

- A scratch check had run out of the user's sight for the third time; the user chose a hook against it (`docs/architecture/hooks.md`, "Scratch runs").
- A `timeout` of 10 seconds stands for "short", as the hook can't know how long a script takes.
- Tests: 4 new, seen to fail before the check existed. Plants caught, 3 of 3: the limit ignored, minutes read as seconds, every script taken for the repo's.

### `readme-pages` (Dec 7 2026)

- The README was at 18.5 KB of 20: simulations 1 to 3 moved word for word to `docs/simulations/`, a short version with the main figures left behind. The docs check treats the new pages as it does the README.
- Before simulation 4: the settled line measured for pushes near the centre, at most 0.006 spacings of lever arm off (`docs/research/DAMPING.md`, "Near the centre"), so it stays.
- Found: no particle sits at the rod's centre of mass, so a push through it has to be shared between two.
- Tests: the budget table got the new folder, and 1 new; both seen to fail before the check knew the folder.

### `stiffness-sweep` (Dec 7 2026)

- Simulation 3, as planned: slopes −1.000, the fixed-c times on the modes' (318.0, 328.6), every final ω within 0.055 % of J·d / I.
- The modes' fixed-c line isn't smooth: it runs from 285 to 357 below k = 10, in steps, as the last swing outside the 10 % band changes. The plan's table had missed the 285, at k = 1.8, and a first figure with 4 points a decade hid the steps.
- Tests: 7 new. Plants caught, 8 of 8: c scaled twice, k left at 1 (settling and arrival), the final ω read early, the threshold not scaled, a global drag, a block's clock restarted, the modes' masses left out.

### `sweep-plan` (Dec 7 2026)

- The user chose to draw the spin-up time with fixed dashpots too, beside the ones that grow with √k (`docs/SHOWING.md`).
- Timed: 10,000 steps in 3.9 s at k = 100, c = 50, within 2.2e-5 of the modes. A settled run at fixed c costs √k times more steps, so k = 100 would take about 80 s: only k = 10 and 30 are to be simulated, the modes' line going on to 10⁴.

## Phase 3: The dumbbell and the rod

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

## Phase 2: The shared core

In its own part: [buildlog/PHASE_2.md](buildlog/PHASE_2.md).

## Phase 1: Research and the derivation

In its own part: [buildlog/PHASE_1.md](buildlog/PHASE_1.md).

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
