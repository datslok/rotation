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
| 5 | Slow and fast forces | τ = Iα gets better the more slowly the force changes, and fails for a quick push, while the body still bends |
| 6 | The wrong force law | Share the push evenly, or let forces point across the bonds, and the turning disappears: its angular momentum is gone |
| 7 | The least a body must bend | Spinning up faster needs more strain, with a floor set by the sound speed, and a limit where bonds break |

All seven are built. The work order is in [ROADMAP.md](ROADMAP.md), the physics in [docs/THEORY.md](docs/THEORY.md). Every figure draws what the derivation predicts (dashed or dotted) beside what the simulation gave (solid), both labelled, even where they disagree. The pictures with a ▶ under them are from videos: click to watch, pause and step through them. All of them are in [docs/videos/](docs/videos/).

Units throughout: each mass is 1, the springs are 1 long at rest with stiffness k = 1 (where stiffer ones join in, k = 1 is the softest), so one unit of time is √(m/k), the time a mass on a spring takes to swing through one radian of its oscillation.

## Simulation 1: the dumbbell

Two masses, one spring: the simplest body that can turn. Push one mass sideways and look at the other.

![L steps up at the push and stays](docs/figures/dumbbell_L.png)

The push's angular momentum, its size J times its distance d from the centre, is all there from the first instant, and the spring can't change it: it pulls both masses along one line, equally and oppositely. The far mass, meanwhile, has felt nothing yet.

Then the spring stretches, because something has to hold the masses on their circle. A longer dumbbell turns more slowly, so this one settles 0.98 % below J·d / I, the spin of a dumbbell that can't stretch. (I, the moment of inertia, says how hard a body is to set turning.)

**The full story:** [docs/simulations/DUMBBELL.md](docs/simulations/DUMBBELL.md), with what the far mass feels, and why the spin is there before it has moved.

## Simulation 2: the rod

Now a body with something in the middle: 240 particles, 40 along and 6 across, pushed on one corner.

[![The wave crossing the rod](docs/figures/rod_wave_magnified.gif)](docs/videos/rod_wave_magnified.mp4)

▶ [Watch it larger, as a video](docs/videos/rod_wave_magnified.mp4)

Red springs are stretched, blue ones squeezed, and the motion is drawn 100 times larger than it is. The far end lies still until the wave gets there. The first faint signal comes at the speed of sound; the turning comes with the slower bend, behind it.

![The far end's spin, settling](docs/figures/far_end_spin.png)

With strong dashpots, the dampers along the springs, the wobble dies, and the far end settles at J·d / I, to 0.012 %. Nobody told the rod to be rigid: turning as one is what is left when its springs and dashpots have finished.

**The full story:** [docs/simulations/ROD.md](docs/simulations/ROD.md), with how late the turning is, and where 98.4 % of the push's energy went.

## Simulation 3: the stiffness sweep

The same rod and push, on springs up to 10,000 times stiffer.

![Stiffer rods feel the push sooner; calming down takes dashpots too](docs/figures/stiffness_times.png)

The push reaches the far end sooner, exactly in step with the speed of sound (green). The far end also calms down sooner, as long as the dashpots grow with the springs (blue); if they don't, stiffness hardly helps (orange).

Where it ends never changes: all seven rods run to the end settled at J·d / I, to 0.055 %. Stiffness decides when a body turns, never whether.

**The full story:** [docs/simulations/STIFFNESS.md](docs/simulations/STIFFNESS.md), with the final spins, and why the orange line is nearly flat.

## Simulation 4: where you push

Flick a pencil at its tip and it spins; flick it in the middle and it only slides. The same rod and push again, at six places along the rod.

![The final spin against the lever arm](docs/figures/where_you_push.png)

The spin follows J·d / I at both ends of the rod, a straight line through zero: twice as far from the centre, twice the spin. Pushed through the centre, the rod bends like a bow and slides off without turning.

The slide is equally fast every time. A push at the end doesn't spend any of it on turning; it just leaves less for heat.

[![The nearer the centre the push lands, the less the rod turns](docs/figures/three_places_t150.png)](docs/videos/three_places.mp4)

▶ [Watch the video](docs/videos/three_places.mp4)

**The full story:** [docs/simulations/WHERE_YOU_PUSH.md](docs/simulations/WHERE_YOU_PUSH.md), with where the energy for the turning comes from.

## Simulation 5: slow and fast forces

Push a door gently and it swings; hit it with a hammer and it shudders first. The same rod and the same total push, given quickly or slowly.

![The far end's spin against what τ = Iα gives, for a fast, a medium and a slow push](docs/figures/torque_spins.png)

τ = Iα, the textbook rule for how a push changes a body's spin, is badly wrong about the far end when the push is quick. Spread the push over ten of the rod's own bending swings, and the far end follows the rule to 0.37 %.

But lasting long isn't enough. A smooth push given 10 times more slowly is followed 100 times better; one switched on and off only 10 times better, because it still starts with a jolt. What the rule needs is a force that *changes* slowly.

[![The same push all at once, and spread over 3 bends](docs/figures/two_pushes_t480.png)](docs/videos/two_pushes.mp4)

▶ [Watch the video](docs/videos/two_pushes.mp4)

**The full story:** [docs/simulations/SLOW_AND_FAST.md](docs/simulations/SLOW_AND_FAST.md), with both kinds of push, and why nobody notices.

## Simulation 6: the wrong force law

What lets a thing turn? Here is the real rod beside one with a single thing changed: an invented damper on every bond, whose forces point sideways, across the bond.

[![Two rods after the same push: only the one with real forces is still turning](docs/figures/giving_up_t1100.png)](docs/videos/giving_up.mp4)

▶ [Watch the video](docs/videos/giving_up.mp4)

Same push, same springs, nothing instant. The real rod keeps turning. The other one starts to, and then gives up, with nobody touching it. It still slides just as fast, but its angular momentum has vanished.

So what lets a body turn is the direction of the forces inside it, not their speed.

**The full story:** [docs/simulations/WRONG_FORCE.md](docs/simulations/WRONG_FORCE.md), with the first invented law, how fast the turning dies, and what real friction does instead.

## Simulation 7: the least a body must bend

You spin up a merry-go-round by its edge, and its middle comes along. The material in between has to drag it along, and it can only do that by bending. How little bending can you get away with?

[![A suddenly pushed wheel beside a gently pushed one](docs/figures/two_wheels_t0.5.png)](docs/videos/two_wheels.mp4)

▶ [Watch the video](docs/videos/two_wheels.mp4)

The left wheel was pushed suddenly. Its rim is turning already, and its spokes, straight a moment ago, show that the middle still knows nothing of it.

![The bend inside the wheel, growing as r²](docs/figures/bend_inside.png)

Each ring of the wheel drags along everything inside it, so the rim bends most: by αr² / 8v² at distance r, where α is how quickly the spin grows and v the speed of the sideways wave. A gentle push needs just that much. A sudden one bends the wheel more.

[![A whole wheel beside a cracked one](docs/figures/breaking_t4.0.png)](docs/videos/breaking.mp4)

▶ [Watch the video](docs/videos/breaking.mp4)

And if springs snap when stretched too far, every wheel has a fastest spin-up. The right wheel is held at the push that snapped its first spring, and it tears itself apart. The left one gets 10 % less, and the bending doesn't break it.

**The full story:** [docs/simulations/WHEEL.md](docs/simulations/WHEEL.md), with gentle and sudden pushes, small wheels that cheat, how hard is too hard, and how to turn a wheel without bending it.

### Why anything has to give at all

Push the last wagon of a long train. The front wagon can't move before the news reaches it, at the speed of sound. But the train's centre of mass starts moving at once, as Newton's second law says it must. So the train has to get shorter.

[![Newton's rigid train above a train of springs, squeezed, their centres level](docs/figures/train_t0.9.png)](docs/videos/train.mp4)

▶ [Watch the video](docs/videos/train.mp4)

For a steady push, some spring must be squeezed by at least aℓ / v²: a is the train's acceleration, ℓ its length and v the speed of sound. The average spring lands on that line, to 0.3 % for trains of 40 particles or more.

Let the news outrun the sound, through strong dashpots, and the squeeze drops to 16 % of that. It is the speed limit that forces a body to give.

**The full story:** [docs/simulations/TRAIN.md](docs/simulations/TRAIN.md), with the argument step by step, four ways to push, and what the speed of light demands.

## Stiffer and stiffer, towards Newton

Newton's rigid body turns the instant it is pushed. Is that because the push reaches every part at once? No: a push can reach every part at once and turn nothing. What matters is how it is shared.

[![Springs, stiffer springs, Newton's rigid body and the even split, at t = 150](docs/figures/stiffer_to_newton_t150.png)](docs/videos/stiffer_to_newton.mp4)

▶ [Watch the video](docs/videos/stiffer_to_newton.mp4)

The same push, up on the lower left corner, on four bodies. The first two are simulated rods, the second with springs 100 times stiffer: it does the same bending, ten times smaller and ten times sooner. The third is where they are heading, Newton's rigid body, drawn from its formula. All three have the push's angular momentum, J·d, because springs pull only along the line between two particles, and that can't change it, however stiff they are.

The fourth follows an invented law: every particle gets an equal share of the push. It is as rigid and as instant as Newton's, and it only slides. Stiffer springs never lead there.

Our universe adds a speed limit, so nothing in it is exactly rigid. Real things turn by deforming a little, and the rigid body is what that looks like when the deformation is too small and too quick to notice. The whole argument, step by step: [docs/LIMIT.md](docs/LIMIT.md).

Made by `sims/06_stiffer_to_newton.py`, in about a minute and a half. The motion is drawn 100 times larger, and time is in units of √(m/k) of the softer rod.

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
| 4 | The final spin against the lever arm d, six pushes | J·d / I: slope 1, 0 at the centre | left end 1.00011, −0.0007; right end 0.99989, +0.0007 | at most 0.0056 spacings of lever arm |
| 4 | The slide, wherever the push lands | J / M | J / M, all six | same to every digit printed |
| 5 | The error of τ = Iα, a smooth push | slope −2 for slow pushes; from the modes, −2.069 from 3 to 10 bends, −2.002 from 10 to 100 | −2.069 from 3 to 10 bends | same to every digit printed |
| 5 | The error of τ = Iα, a push switched on and off | slope −1; from the modes, −1.000 | −0.999 from 3 to 10 bends | 0.1 % |
| 5 | The error itself at 10 bends, smooth and switched | from the modes, 0.3698 % and 2.1814 % | 0.3700 %, 2.1861 % | +0.05 %, +0.2 % |
| 6 | 100 times stiffer bends a tenth as much, ten times sooner | soft bend at 10t / stiff bend at t = 10 | 9.996 to 10.010 | at most 0.1 % |
| 6 | L is the same at both stiffnesses | J·d = −0.1975 | −0.1975, both | same to every digit printed |
| 6 | The push shared evenly leaves no L | 0, against J·d = −0.1975 | 0 | at most 1.9e-15 |
| 6 | Sideways dampers keep momentum | J | J | largest drift 2.7e-15 |
| 6 | Sideways dampers lose L: what is left at t = 200, 500, 1100 | a rod turning as one (an estimate), 46.13 %, 14.45 %, 1.42 % | 46.65 %, 14.46 %, 1.39 % | at most 5.4 points, at t = 12 |
| 7 | Inside a wheel spun up gently, the bend is K αr² / v² | K = ⅛ for a smooth disc; 0.1258 for this wheel, solved exactly | 0.1257 | +0.6 %, −0.1 % |
| 7 | It grows as r² | power 2; 1.988 solved exactly | 1.991 | −0.5 %, +0.2 % |
| 7 | The most any spring stretches, gentle push, radius 16 | ⅓ αR² for a smooth disc; 1.0519 of it solved exactly | 1.0526 of it | +5.3 %, +0.07 % |
| 7 | The same at radius 5 | ⅓ αR²; 0.6649 of it solved exactly | 0.6657 of it | −33 %, +0.12 % |
| 7 | It grows as R², radius 5 to 16 | power 2; 2.379 solved exactly | 2.378 | +19 %, −0.04 % |
| 7 | The spin-up that snaps the first spring, at 0.1 % stretch, radius 16 | 8v² / R² × 0.1 % = 1.169e-5 for a smooth disc; 1.111e-5 solved exactly | 1.115e-5 | −4.7 %, +0.3 % |
| 7 | The same at radius 5 | 1.197e-4; 1.801e-4 solved exactly | 1.825e-4 | +52 %, +1.3 % |
| 7 | A train's average squeeze when the news arrives, sudden steady push, 10 and 160 particles | aℓ / v² | 1.027 and 0.998 of it | +2.7 %, −0.2 % |
| 7 | Its most squeezed spring, the same trains | at least aℓ / v²; exactly that in a smooth row | 1.353 and 1.275 of it | +35 %, +27 %: the lattice rings |
| 7 | The same for a push growing all the way, 40 particles | at least 2X / ℓ; 3 times that in a smooth row | 2.998 times | −0.07 % |
| 7 | Dashpots that outrun the sound break the minimum, c = 50, 10 particles | below aℓ / v² | 0.164 of it | none: no value predicted |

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
