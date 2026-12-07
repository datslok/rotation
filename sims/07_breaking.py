"""Simulation 7, breaking the wheel: how fast a wheel can be spun up before it tears (docs/THEORY.md, "bonds break").

What it shows: starting to turn takes bending, and springs only bear so much of it. So every wheel has a fastest
spin-up, about 8 v² / R² times the stretch that snaps a spring. Push 10 % less hard, and it holds, until it spins so
fast that spinning alone adds the missing stretch.

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/07_breaking.py
Writes out/07_breaking/: a figure, three CSVs, the animation and a few of its frames as PNGs.
The figure and one frame also go to docs/figures/ for the README and the simulation's page.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from rotation import forces, integrator, lattice, measure, output, panels, predict, runs  # noqa: E402
from rotation.progress import report_progress, start_progress  # noqa: E402
from rotation.vectors import cross, rotate  # noqa: E402

# The same wheel, rim push, springs and time step.
wheel = runs.load_simulation("07_wheel_strain.py")

SIMULATION = "07_breaking"

# A spring stretched by more than this is gone for good (the user's choice, docs/THEORY.md).
BREAKING_STRAIN = 1e-3
# How long the push takes to grow to where bending alone would snap a spring, in crossings. Much quicker and the bend
# lags behind the push; much slower and the wheel spins so fast that spinning stretches it too. RAMPS shows both.
RAMP = 3.0
RAMPS = (0.3, 1.0, 2.0, 3.0, 5.0, 10.0)

# The animation: one wheel's push held from its first snap, the other's held at this share of it.
SAFE_SHARE = 0.9
ANIMATE_UNTIL = 7.0
# The wheels really turn by about 7 degrees, too little to see, so their turn is drawn this many times larger.
TURN_DRAWN = 20.0
# How long the weaker push is followed, off screen, to see when the growing spin snaps that wheel too.
FOLLOW_WEAKER_UNTIL = 14.0
FRAME_EVERY = 0.5
FPS = 25
STILLS = (2.5, 3.5, 4.0, 5.0, 6.0, 7.0)
README_STILL = 4.0


# Squeezing never breaks a spring, and a snapped one never heals.
def still_whole(whole, strains):
    return whole & (strains <= BREAKING_STRAIN)


# The push, as the angular acceleration α = τ / I it would give a rigid wheel: growing steadily, then held.
def strength(t, rate, hold_from):
    return rate * min(t, hold_from)


# How far a rigid wheel has turned by then: the push added up twice.
def turned(t, rate, hold_from):
    if t <= hold_from:
        return rate * t ** 3 / 6.0
    after = t - hold_from
    return rate * (hold_from ** 3 / 6.0 + hold_from ** 2 / 2.0 * after + hold_from * after ** 2 / 2.0)


# The α at which bending alone snaps a spring, from the slow solution of this very wheel.
def bending_snap(body):
    return BREAKING_STRAIN / wheel.exact_stretch(body, 1.0)


# The same for a smooth disc: αR² / 8v_T² is the breaking strain.
def smooth_snap(R):
    return BREAKING_STRAIN / predict.smooth_disc_strain(1.0, R, wheel.K)


def ramp_rate(body, ramp):
    return bending_snap(body) / (ramp * wheel.crossing_time(body))


# The α at the first snap with the stretch from spinning added, which grows as ω². With α = rate · t, ω² is
# α⁴ / 4 rate². Both stretches are the slow ones, with no wobble or lag. Halving the interval finds where they reach
# the limit.
def predicted_snap(body, rate):
    positions, masses, bonds = body
    bending = wheel.exact_strains(body, 1.0)
    spinning = (predict.steady_spin_forces(positions, masses, bonds, 1.0, wheel.K)
                / (wheel.K * forces.bond_lengths(positions, bonds)))
    low, high = 0.0, bending_snap(body)
    for _ in range(50):
        alpha = (low + high) / 2.0
        if np.max(bending * alpha + spinning * alpha ** 4 / (4.0 * rate ** 2)) < BREAKING_STRAIN:
            low = alpha
        else:
            high = alpha
    return high


# Spins a wheel up from rest, its springs snapping as they go. The push grows until `hold_from`, or until the first
# snap, and is then held; it keeps turning as a rigid wheel would, and stays on the rim's particles, loose or not.
# "L_given" is the push's own torque added up, from where the particles really are: what L has to be.
def spin_up(body, rate, until, hold_from=np.inf, stop_at_first_snap=False, dt=wheel.DT, label="spinning up"):
    positions, masses, bonds = body
    push = wheel.full_push(body, 1.0)
    rest = forces.rest_lengths(positions, bonds)
    groups = integrator.dashpot_groups(bonds)
    indices = runs.group_indices(bonds, groups)
    velocities, spring, outside = (np.zeros_like(positions) for _ in range(3))
    whole, active = np.ones(len(bonds), dtype=bool), groups
    strains, L_given, snap_alpha, snap_time = np.zeros(len(bonds)), 0.0, np.nan, np.nan
    steps_per_frame, n_steps = round(FRAME_EVERY / dt), int(np.ceil(until / dt))
    kept = {name: [] for name in ("times", "frames", "strains", "whole", "alpha", "L", "L_given")}
    progress = start_progress(n_steps)
    for step in range(n_steps + 1):
        t = step * dt
        if step > 0:
            outside_next = rotate(strength(t, rate, hold_from) * push, turned(t, rate, hold_from))
            L_given += dt / 2.0 * np.sum(cross(positions, outside))
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, masses, bonds[whole], rest[whole], wheel.K, wheel.C_WEAK, dt, active,
                outside, outside_next)
            L_given += dt / 2.0 * np.sum(cross(positions, outside_next))
            outside = outside_next
            strains = forces.bond_strain(positions, bonds, rest)
            left = still_whole(whole, strains)
            if np.any(left != whole):
                whole, active = left, runs.groups_on(groups, indices, left)
                spring = forces.spring_forces(positions, bonds[whole], rest[whole], wheel.K)
                if np.isnan(snap_alpha):
                    snap_alpha, snap_time = strength(t, rate, hold_from), t
                    hold_from = min(t, hold_from)
                    if stop_at_first_snap:
                        break
        if step % steps_per_frame == 0:
            report_progress(progress, step, label)
            for name, value in (("times", t), ("frames", positions), ("strains", strains), ("whole", whole),
                                ("alpha", strength(t, rate, hold_from)), ("L_given", L_given),
                                ("L", measure.angular_momentum(positions, velocities, masses))):
                kept[name].append(value)
    return {**{name: np.array(values) for name, values in kept.items()}, "snap_alpha": snap_alpha,
            "snap_time": snap_time}


# The α at the first snap, for a push growing over `ramp` crossings. It snaps before twice that, as by then bending
# alone would have stretched a spring twice too far.
def measured_snap(body, ramp):
    return spin_up(body, ramp_rate(body, ramp), 2.0 * ramp * wheel.crossing_time(body), stop_at_first_snap=True,
                   label=f"R = {wheel.radius_by_mass(body):.0f}, growing over {ramp:g} crossings")["snap_alpha"]


def run_all():
    body = lattice.triangular_wheel(wheel.RADIUS)
    sizes = [lattice.triangular_wheel(radius) for radius in wheel.RADII]
    exact_sizes = [lattice.triangular_wheel(radius) for radius in wheel.EXACT_RADII]
    by_ramp = np.array([measured_snap(body, ramp) for ramp in RAMPS])
    return {"body": body, "bending": bending_snap(body), "by_ramp": by_ramp,
            "by_ramp_predicted": np.array([predicted_snap(body, ramp_rate(body, ramp)) for ramp in RAMPS]),
            "R": np.array([wheel.radius_by_mass(size) for size in sizes]),
            "snap": np.array([measured_snap(size, RAMP) for size in sizes[:-1]] + [by_ramp[RAMPS.index(RAMP)]]),
            "snap_exact": np.array([bending_snap(size) for size in sizes]),
            "line_R": np.array([wheel.radius_by_mass(size) for size in exact_sizes]),
            "line_snap": np.array([bending_snap(size) for size in exact_sizes])}


def draw_sizes(result):
    figure, axes = output.new_figure()
    power, _ = wheel.power_law(result["R"], result["snap"])
    R = np.linspace(result["line_R"][0], result["line_R"][-1], 200)
    axes.plot(result["R"], result["snap"] * 1e5, color=output.SERIES[0], marker="o", markersize=9, alpha=0.7,
              linestyle="none", label=f"simulated: falls as R to the power {-power:.2f}")
    axes.plot(result["line_R"], result["line_snap"] * 1e5, color=output.TEXT, marker=".", linestyle=":", linewidth=1.2,
              label="predicted: each wheel, solved exactly")
    axes.plot(R, smooth_snap(R) * 1e5, color=output.TEXT, label="predicted: a smooth disc, 8v² / R² × 0.1 %",
              **output.PREDICTED_STYLE)
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.set_xticks([5, 10, 20], ["5", "10", "20"])
    axes.minorticks_off()
    axes.set_yticks([1, 2, 5, 10, 20], ["1", "2", "5", "10", "20"])
    axes.set_xlabel("the wheel's radius R (spacings)", color=output.TEXT)
    axes.set_ylabel("α when the first spring snaps\n(hundred-thousandths, k/m)", color=output.TEXT)
    axes.set_title("The bigger the wheel, the more gently it must be spun up", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=9, loc="upper right")
    output.add_settings_note(figure, f"A spring snaps when stretched by more than {100 * BREAKING_STRAIN:g} %. Pushed "
                                     f"evenly round the rim, harder and harder,\nreaching the limit after about "
                                     f"{RAMP:g} crossings. v is the shear speed, and a crossing is R / v. Weak "
                                     f"dashpots, c = {wheel.C_WEAK}.\nR is the smooth disc's with the same mass and "
                                     f"moment of inertia.")
    return output.save_figure(figure, SIMULATION, "fastest_spin_up", for_readme=True)


def write_csvs(result):
    folder = output.run_folder(SIMULATION)
    output.write_csv(folder / "fastest_spin_up.csv", [
        ("R", "a", result["R"]), ("alpha_simulated", "k/m", result["snap"]),
        ("alpha_exact", "k/m", result["snap_exact"]), ("alpha_smooth", "k/m", smooth_snap(result["R"]))])
    output.write_csv(folder / "quick_and_slow.csv", [
        ("ramp", "crossings", RAMPS), ("alpha_simulated", "k/m", result["by_ramp"]),
        ("alpha_predicted_with_spinning", "k/m", result["by_ramp_predicted"]),
        ("alpha_predicted_bending_alone", "k/m", [result["bending"]] * len(RAMPS))])


# Plain ASCII: the Windows console can't print Greek letters.
def report(result):
    for ramp, snap, predicted in zip(RAMPS, result["by_ramp"], result["by_ramp_predicted"]):
        print(f"growing over {ramp:g} crossings: snaps at alpha = {snap:.4e}, {snap / result['bending']:.4f} of bending "
              f"alone (predicted with spinning: {predicted / result['bending']:.4f})")
    for R, snap, exact in zip(result["R"], result["snap"], result["snap_exact"]):
        print(f"R = {R:.2f}: snaps at alpha = {snap:.4e}, exact {exact:.4e} ({snap / exact:.4f} of it), smooth disc "
              f"{smooth_snap(R):.4e} ({snap / smooth_snap(R):.4f} of it)")
    print(f"falls as R to the {wheel.power_law(result['R'], result['snap'])[0]:.3f} (exact solution "
          f"{wheel.power_law(result['R'], result['snap_exact'])[0]:.3f}, smooth disc -2)")


# For each particle, its most stretched spring, as a share of what snaps one. Squeezed or snapped ones don't count.
def how_close_to_snapping(body, strains, whole):
    positions, _, bonds = body
    shares = np.where(whole, strains, 0.0) / BREAKING_STRAIN
    closest = np.zeros(len(positions))
    np.maximum.at(closest, bonds[:, 0], shares)
    np.maximum.at(closest, bonds[:, 1], shares)
    return closest


# The body turned further round, as one, so its whole turn is TURN_DRAWN times larger. Cracks and gaps stay true.
def turned_further(body, frame):
    positions, masses, _ = body
    _, angle = measure.best_fit_turn(positions, frame, masses)
    return rotate(frame, (TURN_DRAWN - 1.0) * angle)


# The weaker push grows along with the stronger one and stops growing sooner. Also says when, in crossings, the weaker
# one's wheel snaps after all.
def animated_runs(body, snap_alpha):
    crossing, rate = wheel.crossing_time(body), ramp_rate(body, RAMP)
    weaker_hold = SAFE_SHARE * snap_alpha / rate
    animated = [spin_up(body, rate, ANIMATE_UNTIL * crossing, hold_from=hold_from, label=f"animated, {name}")
                for name, hold_from in (("the weaker push", weaker_hold), ("the stronger", np.inf))]
    longer = spin_up(body, rate, FOLLOW_WEAKER_UNTIL * crossing, hold_from=weaker_hold, stop_at_first_snap=True,
                     label="the weaker push, followed until it snaps")
    return animated, longer["snap_time"] / crossing


def write_animated_csv(body, animated):
    weaker, stronger = animated
    columns = [("t", "crossings", weaker["times"] / wheel.crossing_time(body))]
    for name, run in (("weaker", weaker), ("stronger", stronger)):
        columns += [(f"alpha_{name}", "k/m", run["alpha"]), (f"snapped_{name}", "springs", np.sum(~run["whole"], axis=1)),
                    (f"L_{name}", "m a^2 sqrt(k/m)", run["L"]),
                    (f"L_given_{name}", "m a^2 sqrt(k/m)", run["L_given"])]
    output.write_csv(output.run_folder(SIMULATION) / "breaking.csv", columns)


# The two wheels side by side, and the function that draws one frame of them.
def wheels_figure(body, animated, snap_alpha, weaker_snaps):
    _, _, bonds = body
    figure, all_axes = output.pyplot.subplots(1, 2, figsize=(12.0, 7.0), dpi=100, layout="constrained")
    colours = LinearSegmentedColormap.from_list("stretch", wheel.BEND_COLOURS)
    lines_through = wheel.spokes(body[0])
    reach = wheel.RADIUS + 2.0
    artists = []
    for axes, run, title in zip(all_axes, animated, (f"Held at {100 * SAFE_SHARE:.0f} % of the push that snaps a spring",
                                                     "Held at the push that snapped the first spring")):
        axes.set(xlim=(-reach, reach), ylim=(-reach, reach), aspect="equal")
        axes.set_axis_off()
        axes.set_title(title, loc="left", color=output.TEXT)
        dots = axes.scatter(*run["frames"][0].T, c=np.zeros(len(body[0])), cmap=colours, vmin=0.0, vmax=1.0, s=70,
                            linewidths=0)
        lines = [axes.plot([], [], color=output.TEXT, linewidth=1.6)[0] for _ in lines_through]
        snapped = LineCollection([], colors=output.SERIES[1], linewidths=2.0, zorder=3)
        axes.add_collection(snapped)
        readout = axes.text(0.5, -0.01, "", transform=axes.transAxes, ha="center", va="top", color=output.TEXT)
        artists.append((run, dots, lines, snapped, readout))
    bar = figure.colorbar(artists[0][1], ax=all_axes, shrink=0.6, pad=0.01)
    bar.set_label("each particle's most stretched spring (1 snaps)", color=output.TEXT)
    clock = figure.suptitle("", x=0.01, ha="left", color=output.TEXT)
    crossing = wheel.crossing_time(body)
    output.add_settings_note(figure, f"The turn is drawn {TURN_DRAWN:g} times larger; cracks and gaps are true. "
                                     f"Orange: springs that have snapped, stretched by more than "
                                     f"{100 * BREAKING_STRAIN:g} %. Both are pushed evenly round the rim. Weak "
                                     f"dashpots, c = {wheel.C_WEAK}.\n"
                                     f"A crossing: the time a shear wave takes from the rim to the centre, "
                                     f"{crossing:.1f} √(m/k). Kept up, the left push snaps its wheel too, at "
                                     f"{weaker_snaps:.1f} crossings, as spinning faster also stretches the springs.\n"
                                     f"Only the first snap is a measurement. What follows is for watching: the cracks "
                                     f"follow the lattice's rows, and loose pieces can drift through each other.")

    def draw(frame):
        for run, dots, lines, snapped, readout in artists:
            positions, whole = turned_further(body, run["frames"][frame]), run["whole"][frame]
            dots.set_offsets(positions)
            dots.set_array(how_close_to_snapping(body, run["strains"][frame], whole))
            for line, particles in zip(lines, lines_through):
                line.set_data(*positions[particles].T)
            snapped.set_segments(panels.bond_segments(positions, bonds[~whole]))
            readout.set_text(f"push: {100 * run['alpha'][frame] / snap_alpha:.0f} %      "
                             f"snapped: {np.sum(~whole)} of {len(bonds)} springs")
        clock.set_text(f"Ten per cent less push, and the bending doesn't break it.   "
                       f"{animated[0]['times'][frame] / crossing:.1f} crossings")
    return figure, draw


def animate(body, animated, snap_alpha, weaker_snaps):
    figure, draw = wheels_figure(body, animated, snap_alpha, weaker_snaps)
    times = animated[0]["times"] / wheel.crossing_time(body)
    for t in STILLS:
        draw(int(np.argmin(np.abs(times - t))))
        figure.savefig(output.run_folder(SIMULATION) / f"breaking_t{t:.1f}.png")
    movie = output.animation.FuncAnimation(figure, draw, frames=len(times), blit=False)
    progress = start_progress(len(times))
    return output.save_animation(movie, figure, SIMULATION, "breaking", FPS,
                                 progress_callback=lambda i, n: report_progress(progress, i + 1, "drawing"))


def main():
    result = run_all()
    write_csvs(result)
    report(result)
    print(f"wrote {draw_sizes(result)}")
    snap_alpha = result["by_ramp"][RAMPS.index(RAMP)]
    animated, weaker_snaps = animated_runs(result["body"], snap_alpha)
    write_animated_csv(result["body"], animated)
    print(f"the weaker push, kept up, snaps its wheel at {weaker_snaps:.2f} crossings")
    for name, run in zip(("weaker", "stronger"), animated):
        closest = np.max(np.where(run["whole"], run["strains"], 0.0)) / BREAKING_STRAIN
        print(f"{name} push: {np.sum(~run['whole'][-1])} of {len(run['whole'][-1])} springs snapped, the closest "
              f"unsnapped one at {closest:.3f} of the limit, L off by "
              f"{np.max(np.abs(run['L'] - run['L_given'])) / run['L'][-1]:.1e}")
    print(f"wrote {animate(result['body'], animated, snap_alpha, weaker_snaps)}")
    output.copy_to_readme(output.run_folder(SIMULATION) / f"breaking_t{README_STILL:.1f}.png", output.README_FIGURES)


if __name__ == "__main__":
    main()
