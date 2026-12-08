# The shared core

Covers: `rotation/lattice.py`, `rotation/forces.py`, `rotation/vectors.py`, `rotation/integrator.py`, `rotation/measure.py`, `rotation/output.py`, `rotation/panels.py`, `rotation/modes.py`, `rotation/predict.py`, `rotation/runs.py`

The package `rotation/` holds the physics every simulation shares, as plain functions on numpy arrays, so each one ports to Caracal function for function: the lattices, the forces, the integrator, the measurements, the modes and the output.

## The arrays

- **Positions** `(N, 2)` and **masses** `(N,)`, float64, in the units of [THEORY.md](../THEORY.md): mass 1, spacing 1.
- **Bonds** `(B, 2)`, int64 index pairs, lower index first. A bond is just the two particles it joins; its rest length comes from the starting positions, so the lattice builders need not return it.

## The lattices

`rotation/lattice.py` builds the brief's two bodies, and simulation 7's wheel and train.

- **`dumbbell(length)`:** two unit masses on the x axis, `length` apart, joined by one bond.
- **`triangular_rod(n_along, n_across)`:** `n_across` rows of `n_along` unit masses. Particle p sits at row p // n_along and column p % n_along; a row is √3/2 above the one below, and odd rows are shifted half a spacing right, so every neighbour is one spacing away. Particle 0 is at the origin; the measurements find the centre of mass, so nothing is centred here.
- **Bonds by construction, in a fixed order** (rule 10): for each particle in turn, its right-hand neighbour, then its upper-left and upper-right ones. From an even row these are columns c − 1 and c of the row above; from an odd row, c and c + 1. A distance search would find the same bonds, but its order would depend on how the search runs.
- **The 40 × 6 rod** of simulation 2 has 240 particles and 629 bonds: 39 per row and 79 between each pair of rows.

- **`triangular_wheel(radius)`:** every lattice point within `radius` of one particle at the origin, listed row by row, its bonds in the rod's order. Squared distances on this lattice are whole numbers, so rounding never decides which points are in. It looks the same after a sixth of a turn. Radius 16 has 931 particles.
- **`edge_particles(n_particles, bonds)`:** those with fewer than 6 neighbours, the wheel's rim.
- **`straight_row(n_particles)`:** unit masses along x, one apart, each tied to the next. Nothing holds it straight, so it is for pushes along the row only.

## The forces

`rotation/forces.py` holds every internal force, all central: along the line between a bond's two ends, equal and opposite ([THEORY.md](../THEORY.md)).

- **`rest_lengths`, `bond_lengths`, `bond_strain`:** a body starts unstressed, its rest lengths taken from its starting shape. Strain is the stretch as a fraction of the rest length, positive when stretched.
- **`spring_forces(positions, bonds, rest, k)`:** each bond pulls with k (ℓ − ℓ₀) along itself, one k for the whole body (the user's choice). The per-particle sums use `np.add.at`, which adds the bonds in their listed order, so they round the same way every run.
- **`dashpot_kick(positions, velocities, masses, group, c, tau)`:** the dashpots are not a force but the splitting step chosen in [research/INTEGRATOR.md](../research/INTEGRATOR.md). With positions held fixed, each bond's stretching speed is multiplied by exactly exp(−c (1/mᵢ + 1/mⱼ) τ), through an equal and opposite impulse along the bond. It returns new velocities and changes nothing it is given.
- **A group shares no particle,** or a bond's kick would see velocities another bond had already changed, and the result would depend on the order. Such a group goes at once, vectorised; a group that breaks the rule is refused with a `ValueError`. Splitting the bonds into groups, and their order, belongs to the integrator.

`rotation/vectors.py` has the one 2D cross product, `cross(a, b)` = a_x b_y − a_y b_x, on single vectors or row by row; every torque and angular momentum uses it. `rotate(v, angle)` turns vectors anticlockwise, single or row by row; `sideways(v)` turns them a quarter turn, exactly.

## The integrator

`rotation/integrator.py` steps a body in time, scheme C of [research/INTEGRATOR.md](../research/INTEGRATOR.md).

- **`step(positions, velocities, spring, masses, bonds, rest, k, c, dt, groups, outside_now, outside_next)`:** half a dashpot step over the groups; velocity Verlet for the springs and the outside force; the other half dashpot step, the groups in reverse order, which makes the step symmetric in time and so second order. It returns the new positions, velocities and spring forces; the caller hands the forces back next step, so each step works them out once, and nothing is kept between steps.
- **The outside force** comes in at the step's start and end, as two arrays, and velocity Verlet averages them. A pulse's shape is a named function in its simulation, which fills the arrays; with no outside force both are zeros.
- **`joint_step`:** the same step with all the dashpots solved together, for strong ones and small strains (scheme D there). `forces.joint_dashpot_matrix` is made once per run, `forces.joint_dashpot_kick` applies it; `run_frames(…, joint_dashpots=True)` uses it. Both steps share `spring_step`.
- **`dashpot_groups(bonds)`:** each bond goes into the first group holding neither of its particles, in the bonds' listed order. Fixed by the bonds alone, and works for any body, one with broken bonds too. The 40 × 6 rod gets 6 groups, the fewest possible, as each particle inside has 6 bonds.
- **`impulse(velocities, masses, particle, J)`:** Δv = J / m on one particle, between two steps, as the physics rules ask.
- **`rim_push(positions, masses, rim, torque)`:** the same force on every rim particle, along the rim. On a wheel the forces cancel, so it turns without sliding. A run turns the push with the wheel by `vectors.rotate`, as a function of time, so `run_frames` takes it as an `outside_force`.
- **Second order only once c·dt is small** (below about 0.1; measured in [research/INTEGRATOR.md](../research/INTEGRATOR.md)). L stays exact at any c and dt.

## The measurements

`rotation/measure.py` holds each measured quantity in one function. Each takes whichever particles it is given, so the far end's own slide and turn is the same fit on its patch alone.

- **`centre_of_mass`, `momentum`, `angular_momentum`, `moment_of_inertia`:** L and I about the centre of mass of the particles given.
- **`rigid_fit(positions, velocities, masses)` returns V and ω:** the least-squares slide and turn, weighted by mass, which works out to V = P / M and ω = L / I exactly, so no solver is needed. That is why the whole body's ω is L / I at every instant, and why the spin-up time uses the far end's ω instead ([METHOD.md](../METHOD.md)).
- **`best_fit_turn(rest, positions, masses)` returns the shift and the angle** a body has slid and turned from its rest shape, by least squares weighted by mass: tan θ = Σ m (a × b) / Σ m (a · b), with a and b the offsets from the centre of mass at rest and now. A deformation with no turn in it, such as an even stretch, leaves the angle alone.
- **`deformation(rest, positions, masses)`** is what is left once that slide and turn are taken out: each particle's distance from the rigid shape, in the body's own frame.
- **`local_bend(n_particles, bonds, strains)`:** how bent the lattice is at each particle, √2 times the root mean square strain of its bonds, which gives an even shear's own strain whichever way it points. Only rough on the edge.
- **`angular_momentum_about(point, …)`** takes any fixed point, so a part of a body can be asked for its share; `angular_momentum` is the one about the centre of mass.
- **`stretch_and_bend(rest, bonds, strains)`** splits a rod's strain along its length, slice by slice, into a stretch and a curvature: a straight-line fit across each slice, from the bonds along the rows. Rows are interpolated to the same places, as odd ones sit half a spacing along and a bend would otherwise leak into the stretch.
- **`lattice.last_columns(n_along, n_across, n_columns)`:** the far end's patch, the particles of a rod's last columns in index order; 5 columns for the spin-up time.
- **`omegas`:** the chosen particles' own spin in every frame. **`last_time_outside`:** the spin-up time, None if the run ends outside the band.
- **The energies:** `kinetic_energy`; `spring_energy`, ½k(ℓ − ℓ₀)² over the bonds; `rigid_energy`, ½MV² + ½Iω² from the fit; `wobble_energy`, the kinetic energy minus the rigid part. The springs' energy is left out of the wobble on purpose: a spinning body's steady stretch never decays.
- **`time_below_line(below_since, t, wobble, line)`:** the clock for "settled" ([METHOD.md](../METHOD.md)): the time the wobble went below the line and stayed below, or None while above. A run carries it from check to check and has settled once it is half the slowest period old, so a single dip, as kinetic energy swaps with the springs', doesn't count. The line's fraction, 1e-9, is `SETTLED_FRACTION`, in one place for every run and test.

## The modes

`rotation/modes.py` gives a body's undamped ways of wobbling.

- **`stiffness_matrix(positions, bonds, k)`:** the 2N × 2N matrix of how the springs push back on a small motion; each bond adds k e eᵀ along its unit vector e.
- **`slowest_wobble_period(positions, masses, bonds, k)`:** from the eigenvalues of M^(−1/2) K M^(−1/2), skipping the 3 rigid motions at frequency 0. The 40 × 6 rod's is 2π / 0.01955, as in [research/LATTICE.md](../research/LATTICE.md). Half of it is how long "settled" waits; it is also simulation 2's bending time.

## The predictions

`rotation/predict.py` holds what the derivation predicts, each formula in one function, so a figure's prediction line and a test's expected value come from the same place ([THEORY.md](../THEORY.md), "Predictions the simulations test").

- **`omega_from_impulse(lever, J, I)`:** J·d / I, the lever arm crossed with J over I; the tests' expected spins use it too.
- **`velocities_from_modes`:** a small push's velocities at any time, each mode decaying on its own (`damped_mode_speeds`), with no time step. `omega_from_modes` gives a patch's spin alone, for long stretches of time. `spin_gap_from_modes` gives how far a patch's spin is from L / I during and after a force that lasts, its strength a sum of exponentials.
- **`dumbbell_settled_length(L, masses, k, rest)`:** the stretched length where the spring holds each mass on its circle, k (ℓ − ℓ₀) ℓ³ = L² / μ with μ the reduced mass. Newton's method from the rest length: the left side is convex past ℓ₀, so the first step overshoots and the rest come back down, the same steps every run; it stops once a step moves ℓ by under 4 roundings, and raises after 100 steps. The quartic's closed form was left out: long, and it loses digits to cancellation.
- **`dumbbell_settled_omega`:** L / (μ ℓ²) of that length, below the rest shape's J·d / I.
- **`dumbbell_far_force_early(J, m_pushed, k, length, t)`:** the far mass's force just after the push, along the rod k v²t² / (2ℓ) and sideways k v³t³ / (2ℓ²), v = J / m; valid for t well below √(m/k).
- **`rigid_body_after_impulse(rest, masses, pushed, J, t)`:** Newton's ideal rigid body, sliding at J / M and turning at J·d / I from the instant of the push. An idealisation drawn beside the simulations for comparison, never a result.
- **`steady_spin_forces(positions, masses, bonds, omega, k)`:** each bond's pull in a body spinning steadily, in the limit of ever-stiffer springs, from K u = m ω² a (`balancing_pulls`). The stretch falls as 1 / k, so the forces don't depend on k and are the rigid body's too; rigidity alone wouldn't settle them, as the lattice has more bonds than it needs.

- **`balancing_pulls(positions, bonds, load, k)`:** each bond's pull when the springs balance a load, from K u = load. The 3 rigid motions, which springs can't resist, are made stiff so the matrix can be solved; a balanced load doesn't move them.
- **`slow_spin_up_strains(positions, masses, bonds, push, k)`:** each bond's strain while a push spins a body up too slowly for it to wobble: the springs give each particle what it needs to turn with α = τ / I, less what the push gives it. **`smooth_disc_strain`** is the smooth disc's αR² / 8v_T², **`briefs_strain`** the brief's αR² / 2v_L².

## The runs

`rotation/runs.py` holds what animating simulations share.

- **`run_frames(positions, velocities, masses, bonds, k, c, dt, until, every, progress_label)`:** steps a body from its start, a push already in its velocities, and keeps its positions, its velocities, every bond's strain and its L each `every` time units. The rest lengths come from the start, which must be unstressed. A push that lasts goes in as `outside_force`, a function from the time to every particle's force.
- **`run_frames(…, switch_on_strain)`** can start every dashpot off and switch each on, for good, once its spring has strained that much; `dashpots_on` says which are on in each frame. Without it, all are on.
- **`load_simulation(file_name)`:** a script in `sims/` as a module, so tests and other scripts can use its constants and functions; its name starts with a digit, which an import can't name.

## The output

`rotation/output.py` is what a run leaves behind, in `out/<simulation>/` (git-ignored); the figures the README and the simulations' pages show also go to docs/figures/, and every `.mp4` to `docs/videos/` ([SHOWING.md](../SHOWING.md), "Figures" and "Videos").

- **Off screen:** the module sets matplotlib's `Agg` backend before importing pyplot, and simulations take pyplot from it (`from rotation.output import pyplot`), so no window opens and blocks a run.
- **`write_csv(path, columns)`:** columns as (name, unit, values); the header reads `t [sqrt(m/k)]`. Numbers in `%.17g`, which always read back as the same float and which C's printf writes the same way, so a Caracal run compares value by value. LF endings everywhere, so the same numbers give the same bytes. Columns of different lengths are refused.
- **`run_folder(simulation)`:** makes `out/<simulation>/`.
- **`save_figure(figure, simulation, name, for_readme=False)`:** a PNG in the run folder, copied to docs/figures/ when `for_readme`; the figure is closed after, so a long run doesn't pile them up.
- **`save_animation(movie, figure, simulation, name, fps, for_readme=False)`:** `.mp4` through ffmpeg when matplotlib finds it on `PATH`, else `.gif` through Pillow (`animation_writer` makes the choice, so a test can take the fallback). An `.mp4` is also copied to `docs/videos/`, which GitHub Pages serves; a fallback `.gif` isn't, as the links name an `.mp4`. With `for_readme`, `save_readme_gif` also puts a small looping `.gif` in docs/figures/.
- **The figures' look, in one place:** `SERIES`, the first colours of a validated colour-blind-safe palette in its fixed order (a series keeps its slot in every figure), grey text and grid, and the styles for measured (solid) and predicted (dashed) lines. `new_figure()` gives one plot with quiet axes; `add_settings_note(figure, text)` puts the run's settings in grey under it, as the figure's own x label so the layout makes room.
- **Strain colours:** `strain_colormap()`, squeezed blue, unstrained grey, stretched red, the palette's diverging pair.
- **`magnified_positions(rest, positions, masses, factor)`:** where to draw a body whose motion is too small to see. The best-fit slide (`measure.best_fit_turn`) is magnified as a slide and the turn as a turn, so a rod doesn't look stretched by its own rotation; the deformation left over is magnified in the body's own frame. A factor of 1 draws the body where it is.
- **`panels.animate_panels`** (`rotation/panels.py`) draws several bodies in one animation, stacked or `side_by_side`, bonds coloured, on one clock, each with its readout and, if given, the push's arrows (which follow the particles of a push that lasts), a moving front or a colour scale of its own.
- **`save_animation(..., progress_callback=None)`** passes matplotlib a callback per frame written, so a long animation shows its bar in the visible window.
- **Every function takes the folders as arguments,** defaulting to the repo's own, so tests write to a temporary folder only.

## Tests

What each test file checks: [core-tests.md](core-tests.md).
