# Build log

When each roadmap item was built, why, what was measured, and what was tried and dropped, grouped by phase. At most 10 bullets a branch; when this file passes 30 KB, a finished phase moves to a part of its own in `docs/buildlog/`, listed here.

---

## Phase 8: The relativistic limit (research started early)

### `relativity-research` (Dec 6 2026)

- Started during phase 3 at the user's choice: the part they most want to see is a non-rigid body turning and a rigid one not.
- Found: relativity's rigid solid is elastic, its longitudinal sound at c (Natário 2019); linearised, relativistic elasticity is Navier–Cauchy (its Eq. 76), so our lattice with v_L = c is the most rigid body relativity allows, to first order. A rigid body refusing to turn can't be simulated: Herglotz–Noether says no such motion exists.
- Dropped: particles with light-delayed springs, which lose energy without a field (Clark, Franklin & Mann 2012); a full nonlinear relativistic solver, a research code, not seconds-cheap.

## Phase 7: The write-up

### `honest-limits` (Dec 8 2026)

- From a review the user passed on: the train's page now names the rigid rod's c² / ℓ, the Rindler horizon and Medina (2006), so nobody takes aℓ / c² itself for new.
- Not taken over: that our bound is "the linear version" of the rod's limit. That one caps the acceleration of a rod with no strain, every part pushed; ours is a least strain at any acceleration, pushed from one end.
- `docs/MEASURED.md` opens with where theory and simulation differ by about 1 % or more. The review named two, the dumbbell and the train's worst spring; the largest are the small wheel's, −33 % and +52 %.

### `readme-hook` (Dec 8 2026)

- The user's idea: the README opens on the big question, why things can turn and keep turning, before the stick. The closing questions and "my attempt" are the user's too, and so is the new title, "The origin of rotation" (was "Rotation from deformation").
- Changed from the first wording: the speed limit isn't where the conservation of L comes from, as Newton's world keeps L without one (`docs/LIMIT.md`). It is why nothing can be perfectly rigid.

### `docs-review-phase7` (Dec 8 2026)

- The phase closed, and the Python part with it: marked done in the roadmap and CLAUDE.md. No phase is current. The user then paused the project until Caracal is done.
- A gap found: `docs/research/RELATIVITY.md`, older than simulation 7, called αR² / 2c² the least a turning body must bend. A wheel pushed gently needs less, ⅜ αR² / c² for our lattice with its sound at c; now said there, and the old value is out of phase 8's line.
- The README's train "gets away with a sixth of the squeeze": it is a sixth of the least possible one (0.164), and an eighth of what the same train without dashpots gets (1.353). Now says which.
- Stale: the dumbbell's page pointed to the README's table, now `docs/MEASURED.md`; `.gitignore` to THEORY for the figures. Dropped: that Pages needs a public repo on a free account, unchecked and moot now.
- No simulation rerun: since the figures were made, the shared package only gained the videos' copying. Every still and video in `docs/` that is also in `out/` is byte for byte the same.

### `repo-public` (Dec 8 2026)

- The user made the repo public; Pages serves `docs/` from `main`. All 11 video links answer as `video/mp4`, each the same size as the file here.

### `pages-videos` (Dec 8 2026)

- The user clicked a video on GitHub and got "View raw", no player: GitHub doesn't play an `.mp4` kept in a repo, and sends the raw file as `application/octet-stream`, a download. A file on GitHub Pages came as `video/mp4`. So the links now go through Pages.
- Before going public, privacy compared with Caracal's and ClowderOS's, both public: the same check, the same private words, GitHub's noreply address on every commit, no licence file.
- All 160 commits scanned, 701 file versions, images and videos included: no personal details. The one match was four letters by chance in a video's compressed bytes.
- `.claude/settings.local.json` is now git-ignored, as it can hold local paths.
- The docs check read links' addresses as prose, so two docs linking to one video counted as a repeat; addresses are now left out. Two tests, seen to fail first.

### `readme-story` (Dec 8 2026)

- The README becomes one story in the user's voice; the overview table, the units and the derived-and-measured table moved to `docs/MEASURED.md`. First part written: the opening, the two balls, the rod, and "So what if something were perfectly rigid?".
- The user read that part ("looks good"), and the rest followed: simulations 3 to 7 and the road to Newton, each under a question. Of the graphs, the README keeps the far end's spin and the rods' final spins; the others are on their pages.
- The user's point: the even split is forced by full rigidity. Derived: by full rigidity with relativity (no start of turning) and momentum kept. Rigidity alone isn't enough, as Newton's body shows.

### `invented-law-origin` (Dec 8 2026)

- The user asked for the README to explain where the invented law comes from; planned as a step, not written yet.
- Fixed: `docs/LIMIT.md` credited Emmy Noether with Herglotz–Noether; it was her brother Fritz.

### `videos` (Dec 8 2026)

- All 11 animations, 20 MB, in `docs/videos/`, so they can be watched without running anything; the README's stills link to them. `save_animation` copies each `.mp4` there, so a rerun refreshes it.
- Copied from `out/`, nothing rerun; a frame of each looked at first. Simulations 4 and 5 got their stills in the README, which had shown only their graphs.
- Tests: two extended. Plants caught: the video never copied, the fallback `.gif` copied too.

## Phase 6: The least a body must bend to start turning

### `docs-review-phase6` (Dec 8 2026)

- The phase closed: marked done, phase 7 current in the roadmap and CLAUDE.md.
- Fixed: `docs/research/MINIMUM_STRAIN.md` still opened with the causal bound half as strong, and called the wheel's comparison with the brief's line "not simulated yet"; `docs/SHOWING.md` named only one of the three animations with switching dashpots.
- A gap found: the wheel's page said only a gentle push slips under the brief's line. With weak dashpots a sudden one does too, 1.25 against 1.33 of ⅓ αR², as its figure shows.
- "Still open" in THEORY now lists what the user has yet to check in the causal bound.
- Simulation 7's numbers on its pages and in the README checked against the CSVs; every figure in `docs/figures/` that is also in `out/` is byte for byte the same.
- No simulation rerun: of the old code, only `predict.steady_spin_forces` changed its method, and on the 40 × 6 rod it agrees with the old one to 2e-13.

### `train` (Dec 7–8 2026)

- Simulation 7's train; the user chose a third figure with stronger and stronger dashpots (`docs/SHOWING.md`).
- Measured, sudden push, no dashpots, 10 to 160 particles: the average spring at 1.027 to 0.998 of aℓ / v², the most squeezed one at 1.353 to 1.275. All numbers: `docs/architecture/minimum-strain.md`.
- Strong dashpots under a push that lasts need shorter steps: at c = 50 and dt = 0.05 the spring beside the push came out 60 % too squeezed, and 0.1 % at dt = 0.002.
- THEORY's prediction still had the brief's aℓ / 2v²; now the sharper aℓ / v².
- `docs/architecture/simulations.md` was nearly full, so simulation 7 moved to a file of its own, word for word.
- Tests: 9 new. Plants caught, 8 of 8.

### `train-research` (Dec 7 2026)

- The tail ahead of a lattice's front falls faster than exponentially, checked against DLMF: a row without dashpots is close to causal.
- Found on the way: the causal bound's ½ was a loose step in the argument; done properly it is aℓ / v², reached exactly by a sudden steady push.
- Strong dashpots carry the news ahead of sound, and the strain then falls below the bound, to 16 % of it for 10 particles at c = 50.

### `breaking-turn` (Dec 7 2026)

- The user, on the true-scale animation: "they dont seem to be rotating much". They turn 7° in all, under 1° by the first snap. They chose to have the turn drawn 20 times larger, with spokes (`docs/SHOWING.md`); no number changed.
- One new test: a turn drawn 20 times larger, every gap its true size.

### `breaking-wheel` (Dec 7 2026)

- A scratch run first, to find where bending snaps a spring before spinning does: a push reaching the limit after 1 to 5 crossings snaps it within 1.3 % of bending alone. So 3 crossings.
- The user chose two wheels side by side, 90 % and 100 % of the breaking push (`docs/SHOWING.md`).
- Let go at the first snap, nothing more broke in the next 3 crossings; held, the six snapped springs became 558 in that time.
- The 90 % wheel snaps too, at 7.8 crossings, just after the animation ends: spinning stretches it as well. The heading first said "the wheel stays whole"; now the figure prints when it doesn't.
- With half the time step the first snap came at the same α to 0.03 %, and the snapped springs differed by up to 4 % (72, 150, 354, 636 against 72, 156, 342, 648), so the cracks are for watching only.
- The phase's line on the α where a body starts to break was done here too, as it needs the same runs.
- Tests: 11 new. Plants caught, 9 of 10: squeezing that breaks, springs that heal, a push never held or not held after the snap, its turn wrong, a global drag, the spinning left out, the wrong limit, snapped springs coloured. Missed: a snapped spring pulling for half a step more, which changes neither L nor the first snap.
- The build log's phase 3 moved to its own part, word for word.

### `wheel-strain` (Dec 7 2026)

- Claude recommended measuring with no dashpots; the user doubted it, as none had looked bad in simulation 2. Drawn side by side, a sudden push without them was all spikes, so they chose weak ones (`docs/SHOWING.md`).
- Measured: inside the wheel the bend is 0.1257 αr² / v_T², ⅛ predicted; a gentle push's largest stretch within 0.12 % of the exact solution at four sizes (`docs/architecture/minimum-strain.md`).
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

In its own part: [buildlog/PHASE_3.md](buildlog/PHASE_3.md).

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
