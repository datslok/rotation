# Rotation from deformation

Push one end of a stick and the whole stick starts to turn. It looks instant, but it isn't: the push reaches the far end only as a deformation wave, travelling at the speed of sound in the material. Until the wave gets there, the far end doesn't know anything has happened.

This project shows, with simulations, that rigid-body rotation is what's left once that deformation has settled. Starting, stopping or changing a rotation needs a deformation that has to travel through the body; steady rotation needs only a fixed stretch, which grows as ω². The familiar equations of rotation, ω = J·d / I and τ = Iα, come out as the slow limit of a body whose parts can only push each other through bonds.

## Why this is true in our universe

- **No body is perfectly rigid.** Relativity rules it out: the most rigid motion it allows (Born rigidity) can translate but, by the Herglotz–Noether theorem, cannot change its rotation.
- **Sound is the real bottleneck.** Fundamental constants set the scale of sound speeds in ordinary solids and liquids at about 36 km/s (Trachenko et al., *Science Advances*, 2020), an order of magnitude rather than a strict law; the fastest real sound, in diamond, is about 18 km/s. Both are far below the speed of light, which no push can outrun.
- **Newton's rigid body is a limit, not a case.** Make the bonds stiffer and the body starts turning sooner, but always ends at the same spin. Infinite stiffness means "starts instantly", never "doesn't start".

*(The sources, checked: [docs/research/PRIOR_WORK.md](docs/research/PRIOR_WORK.md) and [docs/research/SOUND_SPEED.md](docs/research/SOUND_SPEED.md).)*

## The simulations

A 2D body made of particles joined by springs that push or pull only along the line between them, with damping inside the bonds. Seven simulations, each building on the one before:

| # | Simulation | What it shows |
|---|---|---|
| 1 | The dumbbell | Angular momentum goes in at the instant of the push; ω wobbles, then settles at J·d / I |
| 2 | The rod | The deformation wave crossing the body, and the wobble dying while the rigid spin stays |
| 3 | The stiffness sweep | Stiffer bodies start turning sooner and end at the same spin |
| 4 | Where you push | Through the centre it slides; off centre ω grows with the lever arm |
| 5 | Slow and fast forces | τ = Iα is exact for slow forces and fails where deformation matters |
| 6 | The wrong force law | A rule that "copies the force" across the body creates angular momentum out of nothing |
| 7 | The least a body must bend | Spinning up faster needs more strain, with a floor set by the sound speed, and a limit where bonds break |

None are built yet. The work order is in [ROADMAP.md](ROADMAP.md), the physics in [docs/THEORY.md](docs/THEORY.md).

## Running it

Python 3 with numpy and matplotlib, their versions pinned in `requirements.txt`; ffmpeg for `.mp4` animations (without it they're saved as `.gif`). The project keeps its own copy of these in `.venv`, made once:

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # .venv/bin/python on Linux and macOS
```

Then:

```
.venv/Scripts/python -I tools/run_tests.py     # every test, then the docs check
.venv/Scripts/python -I sims/01_dumbbell.py    # one simulation, once it exists; output goes to out/
```

Later, the same simulations will be rewritten in Caracal, a language that reads like Python and runs like C++, and checked against these numbers value by value.
