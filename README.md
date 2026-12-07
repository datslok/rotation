# Rotation from deformation

Push one end of a stick and the whole stick starts to turn. It looks instant, but it isn't: the push reaches the far end only as a deformation wave, travelling at the speed of sound in the material. Until the wave gets there, the far end has barely felt a thing.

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

Simulations 1 to 3 are built, 6 partly; the rest are planned. The work order is in [ROADMAP.md](ROADMAP.md), the physics in [docs/THEORY.md](docs/THEORY.md). Every figure draws what the derivation predicts (dashed or dotted) beside what the simulation gave (solid), both labelled, even where they disagree.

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

## Simulation 2: the rod

A body with something in the middle: 240 particles in a long thin lattice, 40 along and 6 across, each joined to its neighbours by springs. Push one corner, and the far end can only find out through the springs in between.

![A bending wave crosses the rod, the far end whips, and the rod starts to turn](docs/figures/rod_wave_magnified.gif)

The push goes up on the lower left corner. Red springs are stretched, blue ones squeezed. The near end bends first, while the far end lies still; then the bend arrives, the far end whips about, and the rod begins to turn. The motion is drawn 100 times larger than it is, because at its true size the rod hardly seems to move.

Time is counted in *sound crossings*: one is the time the fastest sound in the rod needs from end to end.

### The turning comes later than the sound

The push sends out two waves. A faint one, stretching and squeezing, runs ahead at about the speed of sound. The big one is a bend, and it is slower.

The faint one gets to the far end on time. The far corner has moved 1 % as far as a rigid rod's would in one crossing after 0.99 crossings, where the speed of sound predicts 1. How sharp that moment is depends on how small a movement counts: a ten-thousandth of a percent is there at 0.80, and 10 % only at 1.27.

But the turning travels with the bend:

![The whole rod has the push's angular momentum at once; its far half gets its share late](docs/figures/far_half_share.png)

The rod as a whole has all of the push's angular momentum from the first instant, as the dumbbell did. Its far half has none. A rigid rod's far half would hold 24.7 % of it, and this one first reaches that after 2.0 crossings, four times later than sound passes the middle. Before that it even dips the wrong way. So the answer to "how much is the rod turning?" is settled at once, and the answer to "which part of it is?" takes a while.

### The far end joins in

After the push the far end is in no hurry to agree with the rest. With dashpots like the ones above, it would keep swinging for hundreds of crossings. So here is the same push with dashpots 100 times stronger, to see where it all ends:

![The far end's spin swings about, then settles at J·d / I](docs/figures/far_end_spin.png)

The far end first swings the wrong way, then overshoots to 1.8 times the final spin, and only then calms down. From 9.6 crossings on, it stays within 10 % of J·d / I, the spin of a rigid body given the same push. Once the wobble has died, it is 0.012 % away.

That is the claim of this project in one curve. Nobody told the rod to be rigid. Its springs and dashpots only act between neighbours, and turning as one is what is left when they have finished.

The dashed line is a prediction with no time steps in it. A small push splits into the rod's natural ways of wobbling, its *modes*; each one dies away at its own known rate, and adding them up again gives the far end's spin. The simulation stays on that line to about a millionth.

How long this takes is the dashpots' doing as much as the rod's: ten times weaker ones would need about 91 crossings. Where it ends doesn't depend on them at all. Dashpots this strong also pass the push along ahead of the sound wave, which is why the far end stirs so early here; the arrival above was timed without any.

### Most of the push becomes heat

Only 1.6 % of the push's energy ends up as sliding and turning. The other 98.4 % goes into wobble, and from there into heat in the dashpots. One particle out of 240 took the whole push, so it shot off far faster than the rod as a whole could ever go, and most of that speed had to be lost to its neighbours. The dashpots take nearly all the energy and none of the angular momentum: they pull along the line between two particles, just as the springs do.

### How it was made

All with J = 0.01 and k = 1, stepped every 0.05 units of time; one sound crossing is 37.2 of them.

- **The animation:** `sims/02_rod.py`, dashpots c = 0.5, about a minute and a half. It also makes one of a push 100 times harder, at its true size.
- **The two waves and the arrival:** `sims/02_rod_waves.py` draws stretching and bending apart; `sims/02_rod_arrival.py` times the far corner (no dashpots) and the far half's share (c = 0.5).
- **The settling:** `sims/02_rod_settling.py`, c = 50, about 10 seconds. The far end is the last 5 columns, and its spin is the turn that fits their motion best.

## Simulation 3: the stiffness sweep

Newton's rigid body starts turning the instant it is pushed. Real ones don't. So take simulation 2's rod, make its springs stiffer and stiffer, up to 10,000 times, and see where that leads.

![Stiffer rods feel the push sooner; calming down takes dashpots too](docs/figures/stiffness_times.png)

**The push arrives sooner** (green). Sound travels as the square root of the stiffness, so springs 100 times stiffer carry the push across in a tenth of the time. On these axes that is a straight line of slope −1, and the simulation gives −1.000.

**The far end joins in sooner too, if the dashpots keep up** (blue). When they grow with the square root of the stiffness, a stiffer rod is the same rod on a faster clock, so this slope has to be −1. Getting it checks the simulation more than it tests nature.

**If they don't keep up, stiffness hardly helps** (orange). A stiffer rod swings faster, but a dashpot only cares how fast its spring stretches, not how stiff it is. So each second it takes the same share of the wobble, however many swings that second holds. Stiff springs deliver the news; only dashpots make the far end settle down about it.

![However stiff, every rod ends at the same spin](docs/figures/stiffness_omega.png)

And every rod that was run until it settled ends at the same spin, J·d / I, to 0.05 %. The stiffness decides when, never whether, and never how much. So the end of the road, infinite stiffness, means "starts at once", and not "doesn't start".

Made by `sims/03_stiffness.py` in about two minutes: J = 0.01, dashpots c = 50√k or c = 50, and none for the arrival. The time step shrinks as 1 / √k. The orange line beyond its three squares is a prediction only, from the modes, as those runs would take too long. Its small steps are real: which swing is the last one outside the 10 % band changes with the stiffness.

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
| 2 | The first signal reaches the far end (moved 1 % of a rigid rod's way) | L / v_L = 1 crossing | 0.992 | −0.8 % |
| 2 | The same, for other thresholds: 0.0001 %, 0.01 %, 10 % | 1 crossing | 0.804, 0.881, 1.265 | −20 %, −12 %, +27 % |
| 2 | The far end turns with the rod (within 10 % for good), c = 50 | from the modes, 9.57 crossings | 9.57 | none at the 0.013 between samples |
| 2 | The far end's spin once settled | J·d / I = −6.073e-6 | −6.072e-6 | −0.012 % |
| 2 | The far half's share of L once settled, c = 50 | the rigid rod's, 24.684 % | 24.682 % | −0.005 % of it |
| 2 | The push's energy left as sliding and turning | the rigid rod's, 1.6161 % | 1.6161 % | same to every digit printed |
| 2 | L stays through the settling | J·d | J·d | largest drift 4e-15 |
| 3 | The push's arrival against the speed of sound | slope −1 | −1.000 at all four thresholds | at most 0.02 % |
| 3 | The spin-up time, dashpots growing as √k | slope −1 | −1.000 | none printed |
| 3 | The spin-up time at k = 10 and 30, dashpots fixed | from the modes, 318.0 and 328.6 | 318.0, 328.6 | same to every digit printed |
| 3 | The far end's final spin, seven rods | J·d / I | 0.9995 to 1.0005 of it | at most 0.055 % |
| 6 | 100 times stiffer bends a tenth as much, ten times sooner | soft bend at 10t / stiff bend at t = 10 | 9.996 to 10.010 | at most 0.1 % |
| 6 | L is the same at both stiffnesses | J·d = −0.1975 | −0.1975, both | same to every digit printed |

## Running it

Python 3 with numpy and matplotlib, their versions pinned in `requirements.txt`; ffmpeg for `.mp4` animations and the README's small `.gif` (without it every animation is saved as a `.gif`). The project keeps its own copy of these in `.venv`, made once:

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
