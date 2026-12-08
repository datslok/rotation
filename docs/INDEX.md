# Docs

| Doc | What it holds |
|---|---|
| [THEORY.md](THEORY.md) | The physics as decided: the claim, the model, each prediction with its formula, what's still open |
| [METHOD.md](METHOD.md) | How the model is stepped, damped and measured, as the user chose: the dashpots' schemes and strength, "settled", the two times, the far end's ω |
| [MEASURED.md](MEASURED.md) | The seven simulations in a table, the units, and every prediction beside what came out |
| [LIMIT.md](LIMIT.md) | Why Newton's rigid body turns and an evenly shared push doesn't: the limit against exactly instant, what relativity changes, and what forces the even split |
| [SHOWING.md](SHOWING.md) | How each simulation shows the physics, as the user chose: pushes, figures, animations, simulation 6's two invented laws |
| [simulations/DUMBBELL.md](simulations/DUMBBELL.md) | Simulation 1's full story: L at once, the far mass's force, the breathing spring |
| [simulations/ROD.md](simulations/ROD.md) | Simulation 2's full story: the two waves, the late turning, the settling, the heat |
| [simulations/STIFFNESS.md](simulations/STIFFNESS.md) | Simulation 3's full story: arrival, spin-up and final spin against stiffness |
| [simulations/WHERE_YOU_PUSH.md](simulations/WHERE_YOU_PUSH.md) | Simulation 4's full story: the spin against the lever arm, the push through the centre, the slide |
| [simulations/SLOW_AND_FAST.md](simulations/SLOW_AND_FAST.md) | Simulation 5's full story: when τ = Iα holds, a smooth push against a switched one |
| [simulations/WRONG_FORCE.md](simulations/WRONG_FORCE.md) | Simulation 6's full story: two invented laws, the even split and the sideways dampers, and why the turning disappears |
| [simulations/WHEEL.md](simulations/WHEEL.md) | Simulation 7's wheel: how little it can bend and still start turning, gentle and sudden pushes, small wheels, and the push that breaks it |
| [simulations/TRAIN.md](simulations/TRAIN.md) | Simulation 7's train: why a speed limit forces a body to give, how much at least, and what happens when the news cheats |
| [research/PRIOR_WORK.md](research/PRIOR_WORK.md) | The prior work on spin-up and rigidity: Born, Herglotz–Noether, Ehrenfest, Grøn, the rigid rod; whether simulation 7's bound is known |
| [research/SOUND_SPEED.md](research/SOUND_SPEED.md) | How fast a push can travel: the causal limit c, Trachenko's 36 km/s, real materials' sound speeds |
| [research/MINIMUM_STRAIN.md](research/MINIMUM_STRAIN.md) | Simulation 7's bound derived three ways (causality, the wave, the contact), checked in a 1D chain |
| [research/LATTICE.md](research/LATTICE.md) | The triangular lattice: why central springs make it rigid, its elastic constants and wave speeds, a thin strip's bending |
| [research/INTEGRATOR.md](research/INTEGRATOR.md) | Stepping springs with dashpots: why L stays exact, four schemes compared, damping that grows as ω² |
| [research/DAMPING.md](research/DAMPING.md) | How strong the dashpots are: settling against a sharp wave, why no one c does both, what "settled" means |
| [research/RELATIVITY.md](research/RELATIVITY.md) | Can a simulation show a rigid body refusing to turn: relativity's rigid solid (sound at c), its linear equations, honest models and their costs |
| [research/SPIN_UP.md](research/SPIN_UP.md) | The far end after a push: a whip of bending waves, not a ramp; why a sharp push is mostly wobble (4m / M) |
| [BUILDLOG.md](BUILDLOG.md) | When each roadmap item was built, why, and what was measured |
| [buildlog/PHASE_1.md](buildlog/PHASE_1.md) | The build log's phase 1, research and the derivation |
| [buildlog/PHASE_2.md](buildlog/PHASE_2.md) | The build log's phase 2, the shared core |
| [buildlog/PHASE_3.md](buildlog/PHASE_3.md) | The build log's phase 3, the dumbbell and the rod |
| [MISTAKES.md](MISTAKES.md) | Mistakes in Claude's work, each counted; at 3, a rule, skill or hook against it |
| [architecture/core.md](architecture/core.md) | The shared package `rotation/`: the arrays, lattices, forces, integrator, measurements, modes, output and panels |
| [architecture/core-tests.md](architecture/core-tests.md) | What each test of the shared package checks |
| [architecture/simulations.md](architecture/simulations.md) | How a simulation script is laid out, and the run, figures and tests of simulations 1 to 6 |
| [architecture/minimum-strain.md](architecture/minimum-strain.md) | The same for simulation 7: the wheel, the breaking wheel and the train |
| [architecture/testing.md](architecture/testing.md) | The suite's runner and how tests are written |
| [architecture/visible-runs.md](architecture/visible-runs.md) | A run in a window of its own, with a progress bar, so the user can watch it |
| [architecture/docs-check.md](architecture/docs-check.md) | The docs check: budgets, roadmap lines, paths, the index, coverage, repeats |
| [architecture/personal-check.md](architecture/personal-check.md) | Git's hooks keeping personal details out of commits |
| [architecture/hooks.md](architecture/hooks.md) | Claude Code's hooks: branch flow, the roadmap line, heredocs, backups, low priority, scratch runs, docs reminders |

The user's first brief is [project.md](../project.md), at the root.
