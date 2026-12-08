# Roadmap

The origin of rotation: simulations showing that rigid-body rotation is what's left once deformation has settled. A push reaches the far side of a body only as a wave at the sound speed; steady rotation needs only a fixed stretch, but every change of rotation needs a deformation that travels. Python first, then ported to Caracal.

Each phase ends with a **milestone**: a figure or a test you can look at. A phase is done when its milestone works, has tests, and the user has looked at it. Each phase closes with the `docs-review` skill.

Each step is one short line: what it builds, its branch names (for `git log`) and the doc holding its plan. The physics as decided: [docs/THEORY.md](docs/THEORY.md); the user's first brief: [project.md](project.md).

**Principles**
- Honest physics: each figure shows the prediction and the measurement, both labelled; nothing tuned until it "comes out".
- Angular momentum is never faked: central bonds, central damping, an integrator that keeps L.
- Each simulation builds on the one before, and Newton's rigid body is shown as a limit, never as a separate case.
- Caracal-ready: plain functions on arrays, every number also written to CSV.
- Measure before optimising.

**Status:** phases 0 to 7 done, and with them the Python part. **Paused until Caracal is done** (the user's choice, Dec 8 2026): then phase 9, the port. Phase 8 still needs the user's go.

---

## Through every phase

- **Each simulation:** a short script in `sims/`, a page in `docs/simulations/` (what it shows and why first, then how), a short README section, its figures and CSVs in `out/`.
- **Derived and measured, side by side:** a table (`docs/MEASURED.md`) grows with each simulation: the prediction, its formula, what came out.
- **Tests first:** each check in `project.md` ("Checks") becomes a test before the code it guards.
- Each phase gets its detailed steps when it starts.

## Phase 0: Setup (done, Dec 6 2026)

Milestone ✔: the suite passes, and each check catches a planted bug.

- [x] Repo, `.gitattributes` (LF), `.gitignore`, README, ROADMAP, CLAUDE.md in Caracal's sections: `repo-setup`
- [x] Docs skeleton: `docs/INDEX.md`, `THEORY.md`, `BUILDLOG.md`, `MISTAKES.md`; rules `docs`, `working`, `tooling`, `physics`: `repo-setup`
- [x] Skills from Caracal and ClowderOS (`add-test`, `compact-docs`, `docs-review`, `merge-branch`, `new-session`), `run-sim`: `repo-setup`
- [x] Personal check in git's hooks, from Caracal: `repo-setup`
- [x] Docs check from Caracal, its C++ checks left out: `repo-setup`
- [x] Claude hooks: branch flow, roadmap line, heredocs, backups, low priority, docs reminders: `repo-setup`
- [x] The suite's runner, `tools/run_tests.py`, at low priority: `repo-setup`
- [x] The repo on GitHub, private, `main` pushed: `github-repo`
- [x] The updated brief: simulation 7 and the prior work in the plan: `brief-sim7`
- [x] Docs review closes the phase (`docs-review` skill): `docs-review-phase0`

## Phase 1: Research and the derivation (done, Dec 6 2026)

Milestone ✔: `docs/THEORY.md` holds the derivation with sources, each prediction the simulations test with its formula, and the model the user chose.

- [x] Prior work read: Herglotz–Noether, Ehrenfest, Grøn 1979, Pascual-Sánchez et al., the rigid rod: `prior-work` ([PRIOR_WORK](docs/research/PRIOR_WORK.md))
- [x] Sources checked: Born rigidity, the sound-speed bound (Trachenko et al. 2020): `sources-checked` ([SOUND_SPEED](docs/research/SOUND_SPEED.md))
- [x] The minimum-strain argument derived, three routes: `minimum-strain` ([MINIMUM_STRAIN](docs/research/MINIMUM_STRAIN.md))
- [x] The triangular lattice: why central springs make it rigid; its sound speeds, derived: `triangular-lattice` ([LATTICE](docs/research/LATTICE.md))
- [x] Velocity Verlet with dashpots: what stays exact for L when forces depend on velocity: `verlet-dashpots` ([INTEGRATOR](docs/research/INTEGRATOR.md))
- [x] Damping strength: c by each simulation's purpose (0.5 wave, 50 settle); "settled" at 1e-6 wobble energy: `damping-strength` ([DAMPING](docs/research/DAMPING.md))
- [x] The derivation written in `docs/THEORY.md`; the open choices decided by the user, one at a time: `derivation`
- [x] Docs review closes the phase (`docs-review` skill): `docs-review-phase1`

## Phase 2: The shared core (done, Dec 6 2026)

Milestone ✔: in tests, L is kept to 1e-10 through a push, and a rigid rotation fed in stays rigid, its strain growing as ω².

- [x] The project's own Python: `.venv`, numpy and matplotlib pinned in `requirements.txt`: `project-venv`
- [x] Visible runs: a window with a progress bar for the suite, simulations and long checks, as in Caracal: `visible-runs` ([visible-runs](docs/architecture/visible-runs.md))
- [x] Lattices: the dumbbell and the triangular rod, bonds as index pairs: `lattices` ([core](docs/architecture/core.md))
- [x] Forces: springs and dashpots along bonds, pure functions: `forces` ([core](docs/architecture/core.md))
- [x] Velocity Verlet, the impulse, a force over time: `integrator` ([core](docs/architecture/core.md))
- [x] Measurements: centre of mass, P, L, I, best-fit slide and turn, the energy split: `measurements` ([core](docs/architecture/core.md))
- [x] Output: CSV per run, figures off screen, animations (`.mp4`, `.gif` without ffmpeg): `output` ([core](docs/architecture/core.md))
- [x] The brief's checks as tests: P and L kept, L = J·d, rigid stays rigid, the time step halved: `brief-checks`
- [x] Docs review closes the phase (`docs-review` skill): `docs-review-phase2`

## Phase 3: The dumbbell and the rod (done, Dec 6–7 2026)

Milestone ✔: the deformation wave seen crossing the rod, and ω settling at J·d / I.

- [x] Simulation 1, the dumbbell: `dumbbell-plan`, `dumbbell-predict`, `dumbbell-sim`, `dumbbell-readme` ([simulations](docs/architecture/simulations.md))
- [x] The far end's spin-up derived from the modes: a whip, not a ramp: `spin-up-research`, `spin-up-decision` ([SPIN_UP](docs/research/SPIN_UP.md))
- [x] Simulation 2, the rod, its animations: `rod-animation`, `stretch-and-bend`, `two-panels-only`, `sharp-front`, `switching-dashpots` ([SHOWING](docs/SHOWING.md))
- [x] Simulation 2, measured: the arrival, the late turning, the settling, the energy split: `late-turning`, `rod-settling` ([simulations](docs/architecture/simulations.md))
- [x] Strong dashpots solved together: `rod-settling` ([INTEGRATOR](docs/research/INTEGRATOR.md))
- [x] Simulation 2 in the README, its wave as a `.gif`: `rod-readme`
- [x] Docs review closes the phase (`docs-review` skill): `docs-review-phase3`

## Phase 4: The limit (done, Dec 7 2026)

Milestone ✔: the key figure: spin-up time falls as 1 / v_s while the final ω stays at J·d / I.

- [x] Simulation 3, the stiffness sweep: `sweep-plan`, `stiffness-sweep` ([simulations](docs/architecture/simulations.md))
- [x] Each simulation's full story on a page of its own, a short version in the README: `readme-pages`
- [x] A hook: scratch scripts run in the visible window, or within 10 seconds: `scratch-run-hook`
- [x] How precise "settled" is near the centre, before simulation 4: `readme-pages` ([DAMPING](docs/research/DAMPING.md))
- [x] Simulation 4, where you push: `where-you-push` ([simulations](docs/architecture/simulations.md))
- [x] Docs review closes the phase (`docs-review` skill): `docs-review-phase4`

## Phase 5: When τ = Iα holds, and the wrong force law (done, Dec 6–7 2026)

Milestone ✔: the error of τ = Iα against T / t_force, its slope measured and reported.

- [x] Simulation 5, slow and fast forces: `slow-fast-plan`, `slow-and-fast` ([simulations](docs/architecture/simulations.md))
- [x] Simulation 6, three universes: `three-universes`, `universe-forces`, `fully-rigid-name` ([SHOWING](docs/SHOWING.md))
- [x] Simulation 6, stiffer and stiffer, towards Newton: `stiffer-to-newton`, `why-L-is-kept` ([LIMIT](docs/LIMIT.md))
- [x] Simulation 6, the sideways dampers: `sideways-law` ([SHOWING](docs/SHOWING.md))
- [x] Docs review closes the phase (`docs-review` skill): `docs-review-phase5`

## Phase 6: The least a body must bend to start turning (done, Dec 7–8 2026)

Milestone ✔: the peak strain against αR² / v_s², measured against both predicted lines, its prefactor fitted.

- [x] A hook: slow simulations ask the user first, in the visible window too: `slow-run-hook`
- [x] The plan: a wheel, a train, bonds that break; the user's choices: `minimum-strain-plan` ([SHOWING](docs/SHOWING.md))
- [x] The wheel, cut from the triangular lattice, and its rim's even push: `wheel` ([core](docs/architecture/core.md))
- [x] Simulation 7, the wheel's bend: inside it, gentle and sudden, by size: `wheel-strain` ([minimum-strain](docs/architecture/minimum-strain.md))
- [x] Breaking the wheel: springs gone past 0.1 % stretch: `breaking-wheel`, `breaking-turn` ([minimum-strain](docs/architecture/minimum-strain.md))
- [x] The α at which the wheel starts to break, by size, against α_max: `breaking-wheel`
- [x] The lattice's tail ahead of the front checked; the causal bound made twice as strong: `train-research` ([MINIMUM_STRAIN](docs/research/MINIMUM_STRAIN.md))
- [x] Simulation 7, the train: a row pushed lengthwise, its strain against the causal bound aℓ / v²: `train` ([minimum-strain](docs/architecture/minimum-strain.md))
- [x] Docs review closes the phase (`docs-review` skill): `docs-review-phase6`

## Phase 7: The write-up (done, Dec 8 2026)

Milestone ✔: the README tells the whole story, figure by figure, in the user's voice.

- [x] The videos in the repo, each linked from its still: `videos` ([SHOWING](docs/SHOWING.md))
- [x] README rewritten as one story, a person explaining: `readme-story` ([SHOWING](docs/SHOWING.md))
- [x] README: where the invented law comes from, what it stands for: `readme-story` ([LIMIT](docs/LIMIT.md))
- [x] The history checked for personal details; the videos' links through GitHub Pages: `pages-videos`
- [x] The repo public (the user's switch), Pages turned on from `docs/`, every video link tried: `repo-public`
- [x] Docs review closes the phase and the Python part (`docs-review` skill): `docs-review-phase7`
- [x] README opens on the question behind it all, why things can turn: `readme-hook`
- [x] The train's known relatives named; where theory and simulation differ, listed first: `honest-limits`

## Phase 8: The relativistic limit (stretch, only with the user's go)

- [x] Research first: honest relativistic models, started early: `relativity-research` ([RELATIVITY](docs/research/RELATIVITY.md))
- [ ] The minimum strain with c for v_s (aℓ / c² along a line): new only if the prior work doesn't have it
- [ ] The user decides whether and how; no wave-speed clamp passed off as relativity

## Phase 9: Port to Caracal

Waits on Caracal's arrays (its phase 6) and plotting (its phase 8).

- [ ] Each simulation rewritten in Caracal, its CSVs compared value by value with Python's
- [ ] What the port finds missing or awkward in Caracal goes on Caracal's roadmap
