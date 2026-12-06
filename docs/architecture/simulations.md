# The simulations

Covers: `sims/`, `tests/test_dumbbell.py`

Each simulation is a short script in `sims/`, numbered as in the brief, built on the shared package ([core.md](core.md)). What each one shows, and its results against the derivation, are in the README; the physics as decided is in [THEORY.md](../THEORY.md).

## How a script is laid out

- **Named constants at the top:** the body, the push, the damping, the time step, each with why it has that value. Nothing else in the script holds a number of the physics.
- **`run()` returns a dict of arrays,** one per CSV column, with the predictions they are compared against. It does the stepping and nothing else, so a test calls it without writing files.
- **`main()`** writes the CSV and the figures to `out/<simulation>/` (the README's figures also to docs/figures/), then prints predicted against measured in plain ASCII: the Windows console writes cp1252, which has no Greek letters.
- **Tests load the script by path** (`importlib`), as a name starting with a digit can't be imported.
- **Figures** use `output.new_figure` and the palette in `rotation/output.py`: measured solid, predicted dashed or dotted, the run's settings in grey under the plot. Where the two agree closely, the measured line goes underneath, wider, so the prediction shows on top.

## Simulation 1, the dumbbell

`sims/01_dumbbell.py`: unit masses 1 apart, k = 1, c = 0.1, dt = 0.01. The body rests until t = 2, so L's figure shows the step; then J = 0.1 goes straight up on the right mass, which turns it anticlockwise, ω > 0. It steps until settled ([THEORY.md](../THEORY.md), "Settled"), checking every step, at t ≈ 76; about 2 seconds.

- **Every step kept:** t, L, ω (the whole-body fit, which for a dumbbell is also the bond's turning rate), the bond's length, the spring's force on the far mass along the rod's rest direction and across it, the wobble energy.
- **Three figures:** `dumbbell_L` (L against J·d), `dumbbell_omega` (ω against the rest shape's J·d / I and the settled shape's L / I), `dumbbell_far_force` (log-log, the first unit of time after the push, against the t² and t³ laws).

## Simulation 2, the rod

`sims/02_rod.py`, so far its two animations ([THEORY.md](../THEORY.md), "Simulation 2 is animated twice"): the 40 × 6 rod pushed straight up on particle 0, the lower left corner, at c = 0.5, dt = 0.05, to t = 330, about one slowest bending period.

- **`run_wave(J, c, until, every, label)`** keeps the positions and every bond's strain once per time unit.
- **`animate`** draws the bonds coloured by their true strain on a fixed blue–grey–red scale, ending at the 99.5 % quantile of the strain over the whole run, so the corner's first jolt doesn't wash out the wave. A dotted line marks the first signal, v_L·t from the pushed end. Six frames are saved as PNGs to check by eye.
- **Two runs:** J = 0.01 drawn 100× larger, and J = 1 at true scale. The factor is their ratio, so a linear body would look the same in both: what differs is the nonlinearity.
- **About 1.5 minutes** in the visible window (`python -I tools/visible_run.py --timeout 300 sims/02_rod.py`), most of it drawing the 662 frames. The animations stay in `out/02_rod/` until the README's way of showing them is chosen.

## Tests

`tests/test_dumbbell.py` runs the script's `run()` once: L zero before the push and J·d after it to 1e-10; L equal to J ℓ / 2 by hand; it settles; the final ω within 1e-5 of the settled shape's, a bound derived in the test from the settled line (the breathing left at 1e-9 of the push's energy moves ω by at most 6.3e-6), and far from the rest shape's. Plants caught: the far mass pushed, a global drag on velocities, ω from the rest shape's I, no wait before "settled", a line it never gets under.
