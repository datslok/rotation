# The shared core

Covers: `rotation/lattice.py`, `tests/test_lattice.py`, `rotation/forces.py`, `rotation/vectors.py`, `tests/test_forces.py`, `rotation/integrator.py`, `tests/test_integrator.py`, `rotation/measure.py`, `tests/test_measure.py`, `rotation/output.py`, `tests/test_output.py`, `rotation/panels.py`, `rotation/modes.py`, `tests/test_modes.py`, `rotation/predict.py`, `tests/test_predict.py`, `rotation/runs.py`, `tests/test_runs.py`, `tests/test_checks.py`, `tests/test_joint_dashpots.py`

The package `rotation/` holds the physics every simulation shares, as plain functions on numpy arrays, so each one ports to Caracal function for function: the lattices, the forces, the integrator, the measurements, the modes and the output.

## The arrays

- **Positions** `(N, 2)` and **masses** `(N,)`, float64, in the units of [THEORY.md](../THEORY.md): mass 1, spacing 1.
- **Bonds** `(B, 2)`, int64 index pairs, lower index first. A bond is just the two particles it joins; its rest length comes from the starting positions, so the lattice builders need not return it.

## The lattices

`rotation/lattice.py` builds the two bodies of the brief.

- **`dumbbell(length)`:** two unit masses on the x axis, `length` apart, joined by one bond.
- **`triangular_rod(n_along, n_across)`:** `n_across` rows of `n_along` unit masses. Particle p sits at row p // n_along and column p % n_along; a row is √3/2 above the one below, and odd rows are shifted half a spacing right, so every neighbour is one spacing away. Particle 0 is at the origin; the measurements find the centre of mass, so nothing is centred here.
- **Bonds by construction, in a fixed order** (rule 10): for each particle in turn, its right-hand neighbour, then its upper-left and upper-right ones. From an even row these are columns c − 1 and c of the row above; from an odd row, c and c + 1. A distance search would find the same bonds, but its order would depend on how the search runs.
- **The 40 × 6 rod** of simulation 2 has 240 particles and 629 bonds: 39 per row and 79 between each pair of rows.

## The forces

`rotation/forces.py` holds every internal force, all central: along the line between a bond's two ends, equal and opposite ([THEORY.md](../THEORY.md)).

- **`rest_lengths`, `bond_lengths`, `bond_strain`:** a body starts unstressed, its rest lengths taken from its starting shape. Strain is the stretch as a fraction of the rest length, positive when stretched.
- **`spring_forces(positions, bonds, rest, k)`:** each bond pulls with k (ℓ − ℓ₀) along itself, one k for the whole body (the user's choice). The per-particle sums use `np.add.at`, which adds the bonds in their listed order, so they round the same way every run.
- **`dashpot_kick(positions, velocities, masses, group, c, tau)`:** the dashpots are not a force but the splitting step chosen in [research/INTEGRATOR.md](../research/INTEGRATOR.md). With positions held fixed, each bond's stretching speed is multiplied by exactly exp(−c (1/mᵢ + 1/mⱼ) τ), through an equal and opposite impulse along the bond. It returns new velocities and changes nothing it is given.
- **A group shares no particle,** or a bond's kick would see velocities another bond had already changed, and the result would depend on the order. Such a group goes at once, vectorised; a group that breaks the rule is refused with a `ValueError`. Splitting the bonds into groups, and their order, belongs to the integrator.

`rotation/vectors.py` has the one 2D cross product, `cross(a, b)` = a_x b_y − a_y b_x, on single vectors or row by row; every torque and angular momentum uses it. `rotate(v, angle)` turns vectors anticlockwise, single or row by row.

## The integrator

`rotation/integrator.py` steps a body in time, scheme C of [research/INTEGRATOR.md](../research/INTEGRATOR.md).

- **`step(positions, velocities, spring, masses, bonds, rest, k, c, dt, groups, outside_now, outside_next)`:** half a dashpot step over the groups; velocity Verlet for the springs and the outside force; the other half dashpot step, the groups in reverse order, which makes the step symmetric in time and so second order. It returns the new positions, velocities and spring forces; the caller hands the forces back next step, so each step works them out once, and nothing is kept between steps.
- **The outside force** comes in at the step's start and end, as two arrays, and velocity Verlet averages them. A pulse's shape is a named function in its simulation, which fills the arrays; with no outside force both are zeros.
- **`joint_step`:** the same step with all the dashpots solved together, for strong ones and small strains (scheme D there). `forces.joint_dashpot_matrix` is made once per run, `forces.joint_dashpot_kick` applies it; `run_frames(…, joint_dashpots=True)` uses it. Both steps share `spring_step`.
- **`dashpot_groups(bonds)`:** each bond goes into the first group holding neither of its particles, in the bonds' listed order. Fixed by the bonds alone, and works for any body, one with broken bonds too. The 40 × 6 rod gets 6 groups, the fewest possible, as each particle inside has 6 bonds.
- **`impulse(velocities, masses, particle, J)`:** Δv = J / m on one particle, between two steps, as the physics rules ask.
- **Second order only once c·dt is small** (below about 0.1; measured in [research/INTEGRATOR.md](../research/INTEGRATOR.md)). L stays exact at any c and dt.

## The measurements

`rotation/measure.py` holds each measured quantity in one function. Each takes whichever particles it is given, so the far end's own slide and turn is the same fit on its patch alone.

- **`centre_of_mass`, `momentum`, `angular_momentum`, `moment_of_inertia`:** L and I about the centre of mass of the particles given.
- **`rigid_fit(positions, velocities, masses)` returns V and ω:** the least-squares slide and turn, weighted by mass, which works out to V = P / M and ω = L / I exactly, so no solver is needed. That is why the whole body's ω is L / I at every instant, and why the spin-up time uses the far end's ω instead ([THEORY.md](../THEORY.md)).
- **`best_fit_turn(rest, positions, masses)` returns the shift and the angle** a body has slid and turned from its rest shape, by least squares weighted by mass: tan θ = Σ m (a × b) / Σ m (a · b), with a and b the offsets from the centre of mass at rest and now. A deformation with no turn in it, such as an even stretch, leaves the angle alone.
- **`deformation(rest, positions, masses)`** is what is left once that slide and turn are taken out: each particle's distance from the rigid shape, in the body's own frame.
- **`angular_momentum_about(point, …)`** takes any fixed point, so a part of a body can be asked for its share; `angular_momentum` is the one about the centre of mass.
- **`runs.run_frames(…, switch_on_strain)`** can start every dashpot off and switch each on, for good, once its spring has strained that much; `dashpots_on` says which are on in each frame. Without it, all are on.
- **`stretch_and_bend(rest, bonds, strains)`** splits a rod's strain along its length, slice by slice, into a stretch and a curvature: a straight-line fit across each slice, from the bonds along the rows. Rows are interpolated to the same places, as odd ones sit half a spacing along and a bend would otherwise leak into the stretch.
- **`lattice.last_columns(n_along, n_across, n_columns)`:** the far end's patch, the particles of a rod's last columns in index order; 5 columns for the spin-up time.
- **`omegas`:** the chosen particles' own spin in every frame. **`last_time_outside`:** the spin-up time, None if the run ends outside the band.
- **The energies:** `kinetic_energy`; `spring_energy`, ½k(ℓ − ℓ₀)² over the bonds; `rigid_energy`, ½MV² + ½Iω² from the fit; `wobble_energy`, the kinetic energy minus the rigid part. The springs' energy is left out of the wobble on purpose: a spinning body's steady stretch never decays.
- **`time_below_line(below_since, t, wobble, line)`:** the clock for "settled" ([THEORY.md](../THEORY.md)): the time the wobble went below the line and stayed below, or None while above. A run carries it from check to check and has settled once it is half the slowest period old, so a single dip, as kinetic energy swaps with the springs', doesn't count. The line's fraction, 1e-9, is `SETTLED_FRACTION`, in one place for every run and test.

## The modes

`rotation/modes.py` gives a body's undamped ways of wobbling.

- **`stiffness_matrix(positions, bonds, k)`:** the 2N × 2N matrix of how the springs push back on a small motion; each bond adds k e eᵀ along its unit vector e.
- **`slowest_wobble_period(positions, masses, bonds, k)`:** from the eigenvalues of M^(−1/2) K M^(−1/2), skipping the 3 rigid motions at frequency 0. The 40 × 6 rod's is 2π / 0.01955, as in [research/LATTICE.md](../research/LATTICE.md). Half of it is how long "settled" waits; it is also simulation 2's bending time.

## The predictions

`rotation/predict.py` holds what the derivation predicts, each formula in one function, so a figure's prediction line and a test's expected value come from the same place ([THEORY.md](../THEORY.md), "Predictions the simulations test").

- **`omega_from_impulse(lever, J, I)`:** J·d / I, the lever arm crossed with J over I; the tests' expected spins use it too.
- **`velocities_from_modes`:** a small push's velocities at any time, each mode decaying on its own (`damped_mode_speeds`), with no time step.
- **`dumbbell_settled_length(L, masses, k, rest)`:** the stretched length where the spring holds each mass on its circle, k (ℓ − ℓ₀) ℓ³ = L² / μ with μ the reduced mass. Newton's method from the rest length: the left side is convex past ℓ₀, so the first step overshoots and the rest come back down, the same steps every run; it stops once a step moves ℓ by under 4 roundings, and raises after 100 steps. The quartic's closed form was left out: long, and it loses digits to cancellation.
- **`dumbbell_settled_omega`:** L / (μ ℓ²) of that length, below the rest shape's J·d / I.
- **`dumbbell_far_force_early(J, m_pushed, k, length, t)`:** the far mass's force just after the push, along the rod k v²t² / (2ℓ) and sideways k v³t³ / (2ℓ²), v = J / m; valid for t well below √(m/k).
- **`rigid_body_after_impulse(rest, masses, pushed, J, t)`:** Newton's ideal rigid body, sliding at J / M and turning at J·d / I from the instant of the push. An idealisation drawn beside the simulations for comparison, never a result.
- **`steady_spin_forces(positions, masses, bonds, omega, k)`:** each bond's pull in a body spinning steadily, in the limit of ever-stiffer springs, from K u = m ω² a by least squares, which leaves out the 3 rigid motions. The stretch falls as 1 / k, so the forces don't depend on k and are the rigid body's too; rigidity alone wouldn't settle them, as the lattice has more bonds than it needs.

## The runs

`rotation/runs.py` holds what animating simulations share.

- **`run_frames(positions, velocities, masses, bonds, k, c, dt, until, every, progress_label)`:** steps a body from its start, a push already in its velocities, and keeps its positions, every bond's strain and its L each `every` time units. The rest lengths come from the start, which must be unstressed.
- **`load_simulation(file_name)`:** a script in `sims/` as a module, so tests and other scripts can use its constants and functions; its name starts with a digit, which an import can't name.
- **Tests** (`tests/test_runs.py`): a frame at the start and one each interval; each frame's strain its bonds' strain; L the push's in every frame, to 1e-10; the last frame equal, bit for bit, to stepping by hand.

## The output

`rotation/output.py` is what a run leaves behind, in `out/<simulation>/` (git-ignored); the figures the README shows also go to docs/figures/, made by the first run that saves one ([SHOWING.md](../SHOWING.md), "Figures").

- **Off screen:** the module sets matplotlib's `Agg` backend before importing pyplot, and simulations take pyplot from it (`from rotation.output import pyplot`), so no window opens and blocks a run.
- **`write_csv(path, columns)`:** columns as (name, unit, values); the header reads `t [sqrt(m/k)]`. Numbers in `%.17g`, which always read back as the same float and which C's printf writes the same way, so a Caracal run compares value by value. LF endings everywhere, so the same numbers give the same bytes. Columns of different lengths are refused.
- **`run_folder(simulation)`:** makes `out/<simulation>/`.
- **`save_figure(figure, simulation, name, for_readme=False)`:** a PNG in the run folder, copied to docs/figures/ when `for_readme`; the figure is closed after, so a long run doesn't pile them up.
- **`save_animation(movie, figure, simulation, name, fps, for_readme=False)`:** `.mp4` through ffmpeg when matplotlib finds it on `PATH`, else `.gif` through Pillow (`animation_writer` makes the choice, so a test can take the fallback). With `for_readme`, `save_readme_gif` also puts a small looping `.gif` in docs/figures/.
- **The figures' look, in one place:** `SERIES`, the first colours of a validated colour-blind-safe palette in its fixed order (a series keeps its slot in every figure), grey text and grid, and the styles for measured (solid) and predicted (dashed) lines. `new_figure()` gives one plot with quiet axes; `add_settings_note(figure, text)` puts the run's settings in grey under it, as the figure's own x label so the layout makes room.
- **Strain colours:** `strain_colormap()`, squeezed blue, unstrained grey, stretched red, the palette's diverging pair.
- **`magnified_positions(rest, positions, masses, factor)`:** where to draw a body whose motion is too small to see. The best-fit slide (`measure.best_fit_turn`) is magnified as a slide and the turn as a turn, so a rod doesn't look stretched by its own rotation; the deformation left over is magnified in the body's own frame. A factor of 1 draws the body where it is.
- **`panels.animate_panels`** (`rotation/panels.py`) draws several bodies stacked in one animation, bonds coloured, on one clock, each with its readout and, if given, the push's arrows, a moving front or a colour scale of its own.
- **`save_animation(..., progress_callback=None)`** passes matplotlib a callback per frame written, so a long animation shows its bar in the visible window.
- **Every function takes the folders as arguments,** defaulting to the repo's own, so tests write to a temporary folder only.

## Tests

`tests/test_checks.py`, the brief's checks on a settled body, as the user chose to read them: an 8 × 4 rod pushed on its first corner at c = 50 settles with its far end's ω, the last 2 columns, within 0.1 % of J·d / I; and halving dt changes the whole body's ω by less than 1e-6 at t = 200, past settling. A run that hasn't settled by t = 400 fails rather than hangs. The brief's other checks sit with the code they test, in `tests/test_integrator.py`.

`tests/test_predict.py`: a steady spin's forces, a dumbbell's by hand (m ω² ℓ / 2), a rod's adding up to each particle's pull towards the centre, the same at k = 1 and 10⁴; Newton's rigid body starting at its rest shape, sliding at J / M and turning at J·d / I (by the best-fit turn, to 1e-13), keeping every bond's length; J·d / I by hand for a dumbbell (exactly −J / ℓ) and equal to L / I after a push on a rod; the settled length balancing the spring against the circling, to 8 roundings of k ℓ (the stretch is a small difference, so it is not checked relative to itself), and keeping L, for equal and unequal masses; a gentle spin's stretch at its first-order L² / (μ k ℓ₀³); the settled ω below the rest shape's; the far mass's force zero at the push, then within 1 % of the t² and t³ laws over five steps at c = 0.1.

`tests/test_joint_dashpots.py`: the joint kick keeping P and L on a misshapen body, equal to the one-bond kick on one bond, two halves making a whole, turning with the body; the joint step meeting the other as dt², and following the modes at c = 50; the modes' formula against a matrix exponential.

`tests/test_modes.py`: a dumbbell's one wobble at √(k (1/m₁ + 1/m₂)), exact; the 40 × 6 rod's slowest at the research's 0.01955; four times stiffer, half the period.

`tests/test_output.py`, the magnified picture: a factor of 1 drawing the body where it is; a slide and turn magnified as a slide and turn; an even stretch, turned, magnified as a larger stretch turned further. Then, in a temporary folder: awkward numbers (0.1 + 0.2, 1/3, 1e-300) reading back exactly; the header with units; the same numbers giving the same bytes, no carriage returns; unequal columns refused; a figure a real PNG (its first 8 bytes), in `out/` only or also in the README's folder, and closed; ffmpeg or Pillow chosen; an animation an `.mp4` with ffmpeg (skipped where it is missing) and a `.gif` without.

`tests/test_measure.py`: a two-mass body worked by hand (R, P, L, I, the kinetic, rigid and spring energies, exact); the closed-form fit against numpy's general least squares on a random body with unequal masses; a rigid motion coming back exactly with no wobble energy; right after a push, the whole body's ω already J·d / I and the far end's 0; the far end's patch; the wobble as the kinetic energy left over, 0 for a stretch alone; the settled clock keeping its time and resetting above the line; without damping, the energy error quartering when dt halves; a dashpot kick never raising the kinetic energy. The other test files use `rotation/measure.py` for P and L, now that it is checked by hand. The best-fit turn: a slide and turn of a random body with unequal masses coming back exactly; an even stretch not turning it; for an uneven deformation, the weighted misfit's slope zero at the angle found (the test that caught the masses left out).

`tests/test_integrator.py`: the groups (every bond once, no shared particle, 6 for the rod, the listed order kept); the impulse, and L = (r − R) × J right after it; a force growing in a straight line giving P = at²/2 to rounding; a step changing nothing it is given; one step's damping exactly the dashpot's factor; P and L kept to 1e-10 through a push at c = 0.5 and 50; halving dt quartering the error at c = 0.5 and 5; and a spinning rod's strain growing as ω² and staying under twice its steady stretch ω²N²/8 (the user's reading of "rigid stays rigid").

`tests/test_forces.py`: the cross product; a rotation (a quarter turn, lengths kept, the angle added); strain; no force in the starting shape; a stretched dumbbell pulling with k × stretch and a squeezed one pushing; no net force or torque about two points on a jiggled rod (a fixed seed); a dashpot kick keeping momentum and angular momentum to rounding, slowing the stretching by exactly the predicted factor, unequal masses included, and leaving sideways motion and a rigid spin alone; a group with a shared particle refused.

`tests/test_lattice.py`: the dumbbell's two masses and one bond of the given length; the 40 × 6 rod's counts, every bond of length 1 to 1e-12, each bond listed once, lower index first, in order; six neighbours away from the edges; the bonds equal to every pair one spacing apart, found by brute force; and exactly 3 zero modes of the rigidity matrix, so the rod moves freely only as a rigid body ([research/LATTICE.md](../research/LATTICE.md)).
