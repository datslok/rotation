# Build log, phase 2: The shared core

Part of [BUILDLOG.md](../BUILDLOG.md).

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
