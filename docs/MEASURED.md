# Derived and measured

What the derivation predicts, and what the simulations gave, side by side, even where they disagree.

## Where they differ

Every prediction that was off by about 1 % or more, and why. The rest agree more closely, and all of them are in [the full table](#each-prediction-and-its-result).

| Sim | What was predicted | Off by | Why |
|---|---|---|---|
| 1 | The dumbbell's final spin, J·d / I | −1 % | The spinning spring stretches, so I grows. With the stretch counted, they agree to 3 parts in a million |
| 2 | When the push's first signal reaches the rod's far end | −20 % to +27 % | The signal has no sharp edge, so it depends on how small a movement counts. At 1 % of a rigid rod's motion it is −0.8 % |
| 6 | How fast sideways dampers eat the angular momentum | up to 5.4 % of the push's | The estimate takes the rod to turn as one, and just after the push it is still bending |
| 7 | How much a gently pushed wheel must bend, and how that grows with size | −33 % (radius 5), +5 % (radius 16); power 2.38, not 2 | The formula is for a smooth disc, and the wheel is made of particles. Each wheel's own exact solution agrees to 0.12 % |
| 7 | The spin-up that snaps a wheel's first spring | +52 % (radius 5), −5 % (radius 16) | The same. Each wheel's own exact solution agrees to 1.3 % |
| 7 | The train's average squeeze, 10 particles | +3 % | A short row; within 0.3 % from 40 particles up |
| 7 | The train's most squeezed spring | +27 % to +35 % | A row of particles can't carry a sharp front, so it rings behind it |

One more looks like a disagreement and isn't. With very strong dashpots, the train is squeezed by only 16 % of the "least possible" amount. That minimum assumes that no news outruns the sound, and those dashpots were put in to break exactly that.

## The seven simulations

Each builds on the one before. The physics they test is in [THEORY.md](THEORY.md).

| # | Simulation | What it shows |
|---|---|---|
| 1 | The dumbbell | Angular momentum goes in at the instant of the push; the spin is there at once, and settles a little below J·d / I as the spinning spring stretches |
| 2 | The rod | The deformation wave crossing the body, and the wobble dying while the rigid spin stays |
| 3 | The stiffness sweep | Stiffer bodies start turning sooner and end at the same spin |
| 4 | Where you push | Through the centre it slides; off centre ω grows with the lever arm |
| 5 | Slow and fast forces | τ = Iα gets better the more slowly the force changes, and fails for a quick push, while the body still bends |
| 6 | The wrong force law | Share the push evenly, or let forces point across the bonds, and the turning disappears: its angular momentum is gone |
| 7 | The least a body must bend | Spinning up faster needs more strain, with a floor set by the sound speed, and a limit where bonds break |

Units throughout: each mass is 1, the springs are 1 long at rest with stiffness k = 1 (where stiffer ones join in, k = 1 is the softest), so one unit of time is √(m/k), the time a mass on a spring takes to swing through one radian of its oscillation.

## Each prediction and its result

The formulas are from [THEORY.md](THEORY.md). Each simulation adds a few rows.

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
