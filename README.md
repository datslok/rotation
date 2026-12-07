# Rotation from deformation

Push one end of a stick and the whole stick starts to turn. It looks instant, but it isn't: the push reaches the far end only as a deformation wave, travelling at the speed of sound in the material. Until the wave gets there, the far end doesn't know anything has happened.

This project shows, with simulations, that rigid-body rotation is what's left once that deformation has settled. Starting, stopping or changing a rotation needs a deformation that has to travel through the body; steady rotation needs only a fixed stretch, which grows as ω². The familiar equations of rotation, ω = J·d / I and τ = Iα, come out as the slow limit of a body whose parts can only push each other through bonds.

## Why this is true in our universe

- **No body is perfectly rigid.** Relativity rules it out: the most rigid motion it allows (Born rigidity) can translate but, by the Herglotz–Noether theorem, cannot change its rotation.
- **Sound is the real bottleneck.** Fundamental constants set the scale of sound speeds in ordinary solids and liquids at about 36 km/s (Trachenko et al., *Science Advances*, 2020), an order of magnitude rather than a strict law; the fastest real sound, in diamond, is about 18 km/s. Both are far below the speed of light, which no push can outrun.
- **Newton's rigid body is a limit, not a case.** Make the bonds stiffer and the body starts turning sooner, but always ends at the same spin. Infinite stiffness means "starts instantly", never "doesn't start". Why, and how that differs from a push shared evenly by decree: [docs/LIMIT.md](docs/LIMIT.md).

*(The sources, checked: [docs/research/PRIOR_WORK.md](docs/research/PRIOR_WORK.md) and [docs/research/SOUND_SPEED.md](docs/research/SOUND_SPEED.md).)*

## The simulations

A 2D body made of particles joined by springs that push or pull only along the line between them, with damping inside the bonds. Seven simulations, each building on the one before:

| # | Simulation | What it shows |
|---|---|---|
| 1 | The dumbbell | Angular momentum goes in at the instant of the push; the spin is there at once, and settles a little below J·d / I as the spinning spring stretches |
| 2 | The rod | The deformation wave crossing the body, and the wobble dying while the rigid spin stays |
| 3 | The stiffness sweep | Stiffer bodies start turning sooner and end at the same spin |
| 4 | Where you push | Through the centre it slides; off centre ω grows with the lever arm |
| 5 | Slow and fast forces | τ = Iα is exact for slow forces and fails where deformation matters |
| 6 | The wrong force law | Share the push evenly across the body, instead of along its bonds, and it never turns: the push's angular momentum vanishes |
| 7 | The least a body must bend | Spinning up faster needs more strain, with a floor set by the sound speed, and a limit where bonds break |

Simulation 1 is built, 2 and 6 are partly built; the rest are planned. The work order is in [ROADMAP.md](ROADMAP.md), the physics in [docs/THEORY.md](docs/THEORY.md). Every figure draws what the derivation predicts (dashed or dotted) beside what the simulation gave (solid), both labelled, even where they disagree.

Units throughout: each mass is 1, the springs are 1 long at rest with stiffness k = 1, so one unit of time is √(m/k), the time a mass on a spring takes to swing through one radian of its oscillation.

## Simulation 1: the dumbbell

The simplest body that can turn: two masses joined by one spring. Push one of them sideways, sharply, and watch what the other one knows.

### Angular momentum goes in at the instant of the push

Angular momentum L measures how much a body is turning about its centre of mass: each mass's distance from it, times its speed across that line, added up. A push of size J at a distance d from the centre puts in exactly L = J·d, at the instant it lands. The spring can't change that afterwards: it pulls the two masses towards each other along the line between them, equally and oppositely, so its two turning effects cancel. It can only move L around inside the body.

![L steps up at the push and stays](docs/figures/dumbbell_L.png)

The simulation's L steps from 0 to J·d at the push, and stays there to 1.6e-14 of itself, which is rounding.

### The far mass feels nothing at first

At the instant of the push, the spring lies along the rod at its rest length, so it pulls on neither mass. The far mass gets no force at all, and certainly not a sideways one. Then the pushed mass moves off at speed J (its mass is 1), and the spring does two things at once: it tilts, by an angle of about Jt/ℓ after a time t, and it stretches, by about J²t² / 2ℓ, with ℓ the spring's length. The spring pulls only along itself, so the far mass is pulled along the rod by k J²t² / 2ℓ, and sideways only through the tilt: k J³t³ / 2ℓ².

![The far mass's force grows as t² along the rod and t³ sideways](docs/figures/dumbbell_far_force.png)

On log-log axes those are straight lines of slope 2 and 3. The simulation follows them to every digit printed 0.01 after the push, is 0.8 % below at 0.1, and drifts off by 1, as the bond has swung by then and the small-angle picture no longer holds.

### The spin is there at once

The surprise: the dumbbell's spin ω, how fast it turns, is J·d / I the instant the push lands, where I, the moment of inertia, adds up each mass times its distance from the centre squared. The centre of mass jumps to half the pushed mass's speed, since it is the average of the two masses. Seen from the centre, the pushed mass moves one way at J/2 and the far mass the other way at J/2, across the rod: that is already a turn at J·d / I. The far mass, still at rest, is already turning, about a centre of mass that has walked off without it.

Nothing lies between the two masses, so nothing has to travel before the body turns. Where the turning has to cross the body as a wave, and takes its time, is simulation 2, the rod.

### What wobbles is the spring breathing

![ω starts at J·d / I, breathes, and settles 0.98 % below it](docs/figures/dumbbell_omega.png)

The masses start moving straight, across the rod, but staying on a circle needs a pull towards the centre. So they fly outward until the spring has stretched enough to supply it: k (ℓ − ℓ₀) = μ ω² ℓ, where ℓ₀ is the rest length and μ, the reduced mass, is ½ for two unit masses. They overshoot, and the spring breathes in and out, while the dashpot inside it slowly takes the breathing away.

L can't change, so the spin follows the length: ω = L / I, and a longer dumbbell has a larger I. The spin dips as the dumbbell stretches, swings back as it shortens, and settles where the stretch holds steady, **0.98 % below the brief's J·d / I** for this push. The brief's formula uses the shape at rest; a spinning body of springs has to be stretched, by an amount that grows as ω². So J·d / I is the limit of gentle pushes or stiff springs, and the settled ω matches the stretched shape's L / I to 2.7e-6.

### How it was made

`sims/01_dumbbell.py`: two unit masses one unit apart, one spring of stiffness k = 1 with a dashpot of strength c = 0.1 along it, stepped every 0.01 units of time with velocity Verlet ([docs/THEORY.md](docs/THEORY.md)). The dumbbell rests until t = 2, then the right mass gets J = 0.1 straight up. The run stops once the breathing's energy has stayed below 10⁻⁹ of the energy the push put in for half a breathing period, here at t = 76.45, about 2 seconds of computing. Every step's numbers are in `out/01_dumbbell/dumbbell.csv`; the predictions against the results are in the table below.

## Stiffer and stiffer, towards Newton

Newton's rigid body turns the instant it is pushed. Is that because the push reaches every part at once? No: a push can reach every part at once and turn nothing. What matters is how it is shared.

![Springs, stiffer springs, Newton's rigid body and the even split, at t = 150](docs/figures/stiffer_to_newton_t150.png)

The same push, up on the lower left corner, on four bodies. The first two are simulated rods, the second with springs 100 times stiffer: it does the same bending, ten times smaller and ten times sooner. The third is where they are heading, Newton's rigid body, drawn from its formula. All three have the push's angular momentum, J·d, because springs pull only along the line between two particles, and that can't change it, however stiff they are.

The fourth follows an invented law: every particle gets an equal share of the push. It is as rigid and as instant as Newton's, and it only slides. Stiffer springs never lead there.

Our universe adds a speed limit, so nothing in it is exactly rigid. Real things turn by deforming a little, and the rigid body is what that looks like when the deformation is too small and too quick to notice. The whole argument, step by step: [docs/LIMIT.md](docs/LIMIT.md).

Made by `sims/06_stiffer_to_newton.py`, which also makes the animation, in about a minute and a half. The motion is drawn 100 times larger, and time is in units of √(m/k) of the softer rod.

## Derived and measured

Each prediction, its formula from [docs/THEORY.md](docs/THEORY.md), and what the simulation gave. It grows by a few rows with each simulation.

| Sim | Prediction | Formula, value | Measured | Difference |
|---|---|---|---|---|
| 1 | L enters at the push and stays | J·d = 0.05 | 0.05 | largest drift 1.6e-14 |
| 1 | The far mass feels nothing at the push | 0 | 0, exactly | none |
| 1 | The far mass's force 0.01 after the push | along k J²t² / 2ℓ = 5.0000e-7, sideways k J³t³ / 2ℓ² = 5.0000e-10 | 5.0000e-7, 5.0000e-10 | same to every digit printed |
| 1 | The settled spin, from the shape at rest (the brief's formula) | J·d / I = 0.1 | 0.0990221 | −0.98 % |
| 1 | The settled spin, from the stretched shape | L / I with k (ℓ − ℓ₀) = μ ω² ℓ, 0.0990219 | 0.0990221 | +2.7e-6 |
| 6 | 100 times stiffer bends a tenth as much, ten times sooner | soft bend at 10t / stiff bend at t = 10 | 9.996 to 10.010 | at most 0.1 % |
| 6 | L is the same at both stiffnesses | J·d = −0.1975 | −0.1975, both | same to every digit printed |

## Running it

Python 3 with numpy and matplotlib, their versions pinned in `requirements.txt`; ffmpeg for `.mp4` animations (without it they're saved as `.gif`). The project keeps its own copy of these in `.venv`, made once:

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # .venv/bin/python on Linux and macOS
```

Then:

```
.venv/Scripts/python -I tools/run_tests.py     # every test, then the docs check
.venv/Scripts/python -I sims/01_dumbbell.py    # one simulation; its figures and CSV go to out/
```

Later, the same simulations will be rewritten in Caracal, a language that reads like Python and runs like C++, and checked against these numbers value by value.
