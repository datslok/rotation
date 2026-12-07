# The simulations

Covers: `sims/`, `tests/test_dumbbell.py`, `tests/test_wrong_force.py`, `tests/test_stiffer.py`, `tests/test_stiffness.py`, `tests/test_where_you_push.py`, `tests/test_slow_and_fast.py`, `tests/test_sideways.py`, `tests/test_wheel_strain.py`, `tests/test_breaking.py`

Each simulation is a short script in `sims/`, numbered as in the brief, built on the shared package ([core.md](core.md)). What each one shows is on its page in `docs/simulations/`, its results against the derivation in the README; the physics as decided is in [THEORY.md](../THEORY.md).

## How a script is laid out

- **Named constants at the top:** the body, the push, the damping, the time step, each with why it has that value. Nothing else in the script holds a number of the physics.
- **`run()` returns a dict of arrays,** one per CSV column, with the predictions they are compared against. It does the stepping and nothing else, so a test calls it without writing files.
- **`main()`** writes the CSV and the figures to `out/<simulation>/` (the README's figures also to docs/figures/), then prints predicted against measured in plain ASCII: the Windows console writes cp1252, which has no Greek letters.
- **Tests and other scripts load a script by path** (`runs.load_simulation`, through `importlib`), as a name starting with a digit can't be imported.
- **Figures** use `output.new_figure` and the palette in `rotation/output.py`: measured solid, predicted dashed or dotted, the run's settings in grey under the plot. Where the two agree closely, the measured line goes underneath, wider, so the prediction shows on top.

## Simulation 1, the dumbbell

`sims/01_dumbbell.py`: unit masses 1 apart, k = 1, c = 0.1, dt = 0.01. The body rests until t = 2, so L's figure shows the step; then J = 0.1 goes straight up on the right mass, which turns it anticlockwise, ω > 0. It steps until settled ([METHOD.md](../METHOD.md), "Settled"), checking every step, at t ≈ 76; about 2 seconds.

- **Every step kept:** t, L, ω (the whole-body fit, which for a dumbbell is also the bond's turning rate), the bond's length, the spring's force on the far mass along the rod's rest direction and across it, the wobble energy.
- **Three figures:** `dumbbell_L` (L against J·d), `dumbbell_omega` (ω against the rest shape's J·d / I and the settled shape's L / I), `dumbbell_far_force` (log-log, the first unit of time after the push, against the t² and t³ laws).

## Simulation 2, the rod

`sims/02_rod.py`, its two animations ([SHOWING.md](../SHOWING.md), "Simulation 2 is animated twice"): the 40 × 6 rod pushed straight up on particle 0, the lower left corner, at c = 0.5, dt = 0.05, to t = 330, about one slowest bending period.

- **`run_wave(J, c, until, every, label)`** pushes the corner and hands the stepping to `runs.run_frames`.
- **`animate`** draws the bonds coloured by their true strain on a fixed blue–grey–red scale, ending at the 99.5 % quantile of the strain over the whole run, so the corner's first jolt doesn't wash out the wave. A dotted line marks the sound front, v_L·t from the pushed end; the clock counts sound crossings (`CROSSING`, 37.2). Six frames are saved as PNGs to check by eye.
- **Two runs:** J = 0.01 drawn 100× larger, and J = 1 at true scale. The factor is their ratio, so a linear body would look the same in both: what differs is the nonlinearity.
- **About 1.5 minutes** in the visible window (`python -I tools/visible_run.py --timeout 300 sims/02_rod.py`), most of it drawing the 662 frames. The small push also goes to docs/figures/ as the README's `.gif`.

### Stretching and bending

`sims/02_rod_waves.py` ([SHOWING.md](../SHOWING.md), "stretching and bending"): the small push again, its dashpots switching on (`SWITCH_ON_STRAIN`), to t = 120, a frame every 0.5, split slice by slice by `measure.stretch_and_bend` and drawn in two panels.

- **Measured in a second run, the dashpots always on:** the stretching wave's peak passes x = 10 to 30 at speed 1.002 (a least-squares fit), the bar speed 1 predicted. At x = 20 it peaks at t = 22.5 with a strain of 1.05e-5; bending at t = 44.5 with 2.96e-4, 28 times larger. Without dashpots it isn't that faint, and the same fit gives 0.519, as it picks later ripples for the peak.
- **The first tremor is a faint squeeze,** at the sound front without dashpots, smeared ahead of it with them ([SHOWING.md](../SHOWING.md), "not a wall").
- **Each run's CSV** holds the stretch and the top row's bend at x = 10, 20 and 30. The run takes under a minute (`python -I tools/visible_run.py --timeout 200 sims/02_rod_waves.py`).

### The turning comes late

`sims/02_rod_arrival.py` ([SHOWING.md](../SHOWING.md)), about 10 seconds: two figures, `far_end_arrival` and `far_half_share`, each with its CSV. Times in sound crossings.

| The far corner has moved, of Newton's at 1 crossing | No dashpots | c = 0.5 | Predicted |
|---|---|---|---|
| 0.0001 % | 0.804 | 0.592 | 1 |
| 0.01 % | 0.881 | 0.708 | 1 |
| 1 % | 0.992 | 0.980 | 1 |
| 10 % | 1.265 | 1.501 | 1 |

- **The front isn't sharp:** a lattice lets a faint tail run ahead of v_L, and the dashpots smear it further.
- **The far half's angular momentum** (c = 0.5): the sound front passes the middle at 0.5. The share first dips to −2.3 % at 0.88, the wrong way, as the bulge lifts the far half before it turns it. It reaches half its rigid share (24.7 % of the push's) at 1.46 and all of it at 2.02, four times later than sound. Then it overshoots to 53.7 % at 4.06 and swings, as the rod is still bending; it hasn't settled in this run.
- **The whole rod's** stays at 100 % to 1.3e-13 %.

### The settling

`sims/02_rod_settling.py`, about 10 seconds: the small push at c = 50, the dashpots solved together, to t = 1100. Three figures (`far_end_spin`, `energy_split`, `angular_momentum`) and one CSV.

| | Predicted | Simulated |
|---|---|---|
| Spun up, the far end within 10 % of J·d / I for good | 356.5 (9.57 crossings), from the modes | 356.5 |
| The far end's ω once settled, at t = 1032.5 | J·d / I | 0.012 % below |
| The far half's share of L, at the end | 24.684 %, the rigid rod's | 24.682 % |
| The push's energy left as rigid motion | 1.6161 % | 1.6161 % |
| L | J·d | J·d, to 4e-15 |

- **The far end's ω** swings from −0.67 to 1.80 times J·d / I first, and stays within 1.4e-6 of the modes throughout.
- **The energy:** 96.6 % is heat by t = 5, as the push's jolt is nearly all fast wobble; 98.4 % at the end.
- **The spin-up time is c's as much as the rod's** (from the modes): 3396 at c = 5, 836 at 20, 357 at 50, 227 at 100.
- **Not for arrival times:** at this c the far end stirs at about 0.2 crossings, as the dashpots pass the push on at once between neighbours. The figure says so.

## Simulation 3, the stiffness sweep

`sims/03_stiffness.py` ([SHOWING.md](../SHOWING.md), "Simulation 3"), just under two minutes (`python -I tools/visible_run.py --timeout 300 sims/03_stiffness.py`): two figures and three CSVs, every time in the softest rod's √(m/k).

- **`settle(body, J, far, k, c, until)`** pushes a body and gives its spin-up time, when it settled and the far end's spin then. The step and the sampling shrink as 1 / √k.
- **Runs:** k = 1 to 10⁴ with c = 50√k; k = 10 and 30 with c = 50, as a fixed c costs √k times more steps. The fixed-c line beyond them is the modes' (`predict.omega_from_modes`).
- **`arrivals`** reads all four of simulation 2's thresholds, without dashpots; the figure draws the 1 % one.
- **The final ω** is 0.999877 of J·d / I for every growing-c rod, and 1.000458 and 0.999452 at fixed c: less damped per swing, they are caught at another point of their wobble (a reading, not checked).

## Simulation 4, where you push

`sims/04_where_you_push.py` ([SHOWING.md](../SHOWING.md), "Simulation 4"), just over a minute and a half (`python -I tools/visible_run.py --timeout 300 sims/04_where_you_push.py`): a figure, its CSV and an animation.

- **A push is (particle, share of J) pairs,** so a shared one needs no case of its own. `centre_push` finds the bottom row's two particles either side of the centre and weighs them so their lever arms cancel.
- **`settle(body, push, J, ends, c, until)`** gives each end's own spin once settled, the slide, and L's drift as an absolute number, as through the centre L is 0.
- **`arms_from_spins`** turns a spin into the lever arm it stands for, ω I / J, so an error means the same for every push.
- **The ends are fitted separately:** what is left of the bend turns them opposite ways, and their mean would hide it.
- **The animation** is `panels.animate_panels` with simulation 2's weak dashpots; the arrows' lengths are the push's shares.

## Simulation 5, slow and fast forces

`sims/05_slow_and_fast.py` ([SHOWING.md](../SHOWING.md), "Simulation 5"; the error in [METHOD.md](../METHOD.md)), just over three minutes (`python -I tools/visible_run.py --timeout 400 sims/05_slow_and_fast.py`): two figures, their CSVs and an animation. Times in bends, the slowest bending period.

- **Each shape is written twice:** as a force over time for the run (`SHAPES`), and as a sum of exponentials for the modes (`TERMS`). A test holds them together.
- **The switched push's last moment counts half.** A step averages the force over its two ends, so a jump needs the mean of its two sides for the total to be exactly J. A push's length is rounded to a whole number of steps for the same reason.
- **`push`** gives the far end's spin and Newton's, which is L / I: L is the torque added up at the moment's own lever arm.
- **Slopes are fitted from 3 bends on;** faster pushes still whip the far end about, and the lines aren't straight there.

| The push lasts, bends | Smooth, predicted | Simulated | Switched, predicted | Simulated |
|---|---|---|---|---|
| 0.1 | 157.970 % | 157.985 % | 146.141 % | 146.148 % |
| 0.3 | 115.282 % | 115.285 % | 72.726 % | 72.731 % |
| 1 | 40.097 % | 40.102 % | 21.813 % | 21.814 % |
| 3 | 4.4654 % | 4.4656 % | 7.2719 % | 7.2765 % |
| 10 | 0.3698 % | 0.3700 % | 2.1814 % | 2.1861 % |

## Simulation 6, the wrong force law: three universes

`sims/06_wrong_force.py`, its first animation ([SHOWING.md](../SHOWING.md), "three universes"): simulation 2's rod, hard push (J = 1, true scale), damping and clock, under three sets of laws stacked in one animation, each panel titled with its laws and reading out its angular momentum against the push's J·d.

- **It uses simulation 2's script** (`runs.load_simulation("02_rod.py")`) for the constants and the run, so the first panel is that run and nothing is copied.
- **Ours:** `rod.run_wave`. **Newton's ideal rigid body:** `predict.rigid_body_after_impulse` at each frame's time, an idealisation drawn for comparison. **"Fully rigid relativity", the invented law:** `share_the_push`, Δv = J / M on every particle, then the same integrator, whose springs never stretch. The invented law lives in this script only.
- **Forces as numbers and arrows** ([SHOWING.md](../SHOWING.md)): each panel reads out its largest spring force (Newton's from `predict.steady_spin_forces`), and arrows show where the push lands until t = 30, a second of video.
- **About 1.3 minutes** in the visible window (`python -I tools/visible_run.py --timeout 300 sims/06_wrong_force.py`); four frames saved as PNGs.

## Simulation 6, stiffer and stiffer

`sims/06_stiffer_to_newton.py` ([LIMIT.md](../LIMIT.md)): simulation 2's small push, drawn 100× larger, on four bodies stacked in one animation.

- **`run_springs(body, J, k, until, every)`** scales c by √k and dt by 1 / √k, so a stiffer body is the same one on a faster clock. k = 100 takes 66,000 steps, about 40 s.
- **The invented law and the drawing** are shared: `share_the_push` from simulation 6's first script, `panels.animate_panels` from the package.
- **The CSV** holds each body's L, largest bend (`measure.deformation`) and whole-body angle. `bend_ratios` compares matching moments, the soft rod at 10t with the stiff one at t; the two largest bends in the frames gave 10.83, as the stiff rod's peak falls between frames.
- **About 1.5 minutes** in the visible window (`python -I tools/visible_run.py --timeout 300 sims/06_stiffer_to_newton.py`); a frame every 2 time units, five saved as PNGs, t = 150 also for the README.

## Simulation 6, the sideways dampers

`sims/06_sideways.py` ([SHOWING.md](../SHOWING.md), "sideways"), just under two minutes (`python -I tools/visible_run.py --timeout 300 sims/06_sideways.py`): a figure, its CSV and an animation.

- **`sideways_kick`** is the real dashpot's kick handed positions turned a quarter turn, so it acts across each bond; nothing is copied.
- **`run_sideways`** has its own stepping loop, as the invented law stays out of the shared package: half a sideways kick before and after each ordinary step. At strength 0 it gives `runs.run_frames` bit for bit.
- **`braking_rate`**, c Σ ℓ² / I, is the estimate's: exact for a body turning as one. The rod is still bending, so L strays from it by up to 5.35 points of J·d, at t = 12; by t = 500 the two are 14.46 % and 14.45 %.

## Simulation 7, the wheel's bend

`sims/07_wheel_strain.py` ([SHOWING.md](../SHOWING.md), "Simulation 7"), about two minutes (`python -I tools/visible_run.py --timeout 300 sims/07_wheel_strain.py`): three figures, their CSVs and an animation.

- **`growth`** is the push's strength, up as sin² and then steady; **`turned`** is how far a rigid wheel has turned by then, so the push turns along.
- **Times are in crossings,** R / v_T, rim to centre; R is the smooth disc's with the same mass and I. Tiny pushes only, α = 1e-10: the bend grows in step with α, and the stretch from spinning stays out of it.
- **`measure.local_bend`** gives each particle's shear strain from its own bonds, for the figure inside the wheel and the animation's colours; the other figures take the most stretched spring.
- **The animation** draws the particles as dots and the lattice's straight rows through the centre as spokes.

| | Predicted | Simulated |
|---|---|---|
| Inside, 0.3 R to 0.8 R: K in K α r² / v_T² | ⅛ for a smooth disc, 0.1258 solved exactly | 0.1257 |
| Inside, the power of r | 2, 1.988 | 1.991 |
| Largest stretch over ⅓ αR², growing over 10 crossings, R = 16 | 1, 1.0519 | 1.0526 (no dashpots 1.0529) |
| The same at R = 5, 8, 12 | 1, 0.6649, 0.9122, 0.9592 | 0.6657, 0.9132, 0.9598 |
| Its power of R, 5 to 16 | 2, 2.379 | 2.378 |

Growing over 0, 0.3, 1 and 3 crossings it is 1.251, 1.230, 1.150 and 1.057 with weak dashpots, and 1.686, 1.560, 1.160 and 1.056 with none.

## Simulation 7, breaking the wheel

`sims/07_breaking.py`, a little over two minutes (`python -I tools/visible_run.py --timeout 300 sims/07_breaking.py`): a figure, three CSVs and an animation. The wheel, its push and c = 0.5 come from `sims/07_wheel_strain.py`.

- **`spin_up`** has its own loop, as the breaking rule stays out of the shared package. `whole`, true or false per bond, says which springs are left; their dashpots go with them.
- **The push** grows steadily (`strength`), reaching bending's limit after 3 crossings, and is held from the first snap on. α is read at that snap.
- **`turned_further`** draws the whole body's best-fit turn 20 times larger, rigidly, so cracks and gaps stay true.
- **`predicted_snap`** adds the stretch from spinning, which grows as ω², to the bending's.

| α at the first snap | Bending alone, solved exactly | Smooth disc, 8 v_T² / R² × 0.1 % | Simulated |
|---|---|---|---|
| R = 5 | 1.801e-4 | 1.197e-4 | 1.825e-4 |
| R = 8 | 4.951e-5 | 4.517e-5 | 4.985e-5 |
| R = 12 | 2.195e-5 | 2.105e-5 | 2.201e-5 |
| R = 16 | 1.111e-5 | 1.169e-5 | 1.115e-5 |
| Its power of R | −2.379 | −2 | −2.388 |

Growing over 0.3, 1, 2, 3, 5 and 10 crossings at R = 16, as a share of bending alone: 1.166, 1.000, 0.999, 1.003, 0.988, 0.946 (with spinning, predicted 1.000, 0.999, 0.997, 0.994, 0.983, 0.944).

## Tests

`tests/test_breaking.py`, on a wheel of radius 5: only a stretched spring snaps, and for good; the push grows, then is held, and its turn is that added up twice; the first snap at the slow solution's α, the same with half the time step; spinning bringing it forward; L equal to what the push gave while the wheel tears; a weaker push leaving it whole.

`tests/test_wheel_strain.py`, on a wheel of radius 5: the push's growth, and the turn as that added up twice; L following the torque while the wheel turns, with no slide; an even shear giving its own strain in every direction; a crossing; the radius by mass; twice the push, twice the bend; a gentle push at the exact solution and a sudden one above it, dashpots or not; the brief's line by hand.

`tests/test_sideways.py`, on an 8 × 4 rod: a body turning as one braked at the derived rate, by one short kick; that rate by hand; stretching along a bond left alone; momentum kept and L lost on purpose; with no sideways dampers, the real rod exactly.

`tests/test_slow_and_fast.py`, on an 8 × 4 rod: both pushes deliver all of J, and the modes get the same ones; L follows the torque and P the force, with either dashpot scheme, on a push hard enough to turn the rod; the far end within 1e-4 of the modes; from 5 bends to 50, a smooth push's error 100 times smaller and a switched one's 10 times.

`tests/test_where_you_push.py`, on an 8 × 4 rod: the centre push's shares, with all of J and no L; lever arms; which columns the ends are; both ends at J·d / I once settled; the same slide for every push; L kept.

`tests/test_stiffness.py`, on an 8 × 4 rod 25 times stiffer: five times sooner with growing dashpots, hardly sooner with fixed ones, the same final spin, L kept, the modes' times matched; the arrival five times sooner; the patch's spin from the modes equal to the fit.

`tests/test_stiffer.py`: on a small rod, 100 times stiffer bends a tenth as much ten times sooner, to 1e-3, and L is J·d at both stiffnesses, to 1e-10. Plants caught: the dashpots not scaled, the clock scaled by k instead of √k, a global drag.

`tests/test_wrong_force.py`: the shared push keeps momentum to rounding, moves every particle together, and breaks angular momentum on purpose (L zero where real laws give J·d), as the brief asks of simulation 6's test. Plants caught: the push copied whole (momentum broken too), the push given to one particle (the real law).

`tests/test_dumbbell.py` runs the script's `run()` once: L zero before the push and J·d after it to 1e-10; L equal to J ℓ / 2 by hand; it settles; the final ω within 1e-5 of the settled shape's, a bound derived in the test from the settled line (the breathing left at 1e-9 of the push's energy moves ω by at most 6.3e-6), and far from the rest shape's. Plants caught: the far mass pushed, a global drag on velocities, ω from the rest shape's I, no wait before "settled", a line it never gets under.
