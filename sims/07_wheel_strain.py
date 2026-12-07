"""Simulation 7, the wheel: how much a body must bend to start turning (docs/SHOWING.md, "Simulation 7").

What it shows: hands on the rim can only turn a wheel by bending it, as every ring has to drag along what is inside it.
A gentle push bends it least, by about αR² / 8v_T² at the rim. A sudden one bends it more, by how much depending on the
dashpots.

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/07_wheel_strain.py
Writes out/07_wheel_strain/: three figures and their CSVs, the animation and a few of its frames as PNGs.
The figures and one frame also go to docs/figures/ for the README and the simulation's page.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from rotation import integrator, lattice, measure, output, predict, runs  # noqa: E402
from rotation.progress import report_progress, start_progress  # noqa: E402
from rotation.vectors import rotate  # noqa: E402

SIMULATION = "07_wheel_strain"

K = 1.0
DT = 0.05
# The triangular lattice's shear speed, √(3/8) (docs/research/LATTICE.md): a push along the rim runs inwards as shear.
V_SHEAR = np.sqrt(3.0 * K / 8.0)
# Simulation 2's weak dashpots.
C_WEAK = 0.5
# The angular acceleration at full strength, α = τ / I. So small that the wheel's stretch from spinning, which grows as
# ω², stays about 1e-5 of the bend measured here. The bend grows in step with α, so one value is enough.
ALPHA = 1e-10

# The main wheel, 931 particles, and the smaller ones for the size figure.
RADIUS = 16.0
RADII = (5.0, 8.0, 12.0, 16.0)
# The exact slow solution is cheap, so it is drawn for more sizes.
EXACT_RADII = (5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 18.0, 20.0)
# How long the push takes to grow to full strength, in crossings: the time a shear wave needs from rim to centre.
RISES = (0.0, 0.3, 1.0, 3.0, 10.0)
GENTLE = RISES[-1]
# How long it is followed at full strength, in crossings: the echo from the centre is back at the rim after 2.
HOLD = 3.0
SAMPLE_EVERY = 0.25
# The law inside the wheel is fitted here, as shares of R: the jagged rim and the nearly unbent middle are left out.
FIT_FROM, FIT_TO = 0.3, 0.8

# The animation: a sudden push and one growing over 3 crossings, on one clock.
ANIMATED_RISES = (0.0, 3.0)
ANIMATE_UNTIL = 4.5
FRAME_EVERY = 0.5
FPS = 25
# Drawn as if α were this, so a spoke's lag, about αR² / 3, is some 15 degrees.
DRAWN_ALPHA = 0.003
MAGNIFY = DRAWN_ALPHA / ALPHA
# The user's switching dashpots (docs/SHOWING.md): each comes on once its spring is strained by this share of αR² / 3.
SWITCH_ON_SHARE = 0.05
STILLS = (0.5, 1.0, 2.0, 4.0)
# The rim is turning and the middle still at rest.
README_STILL = 0.5
# Pale is unbent, dark is bent: one colour, as twisting stretches one diagonal and squeezes the other.
BEND_COLOURS = ["#efefef", "#257de0", "#0b2545"]


# The push's strength at time t, from 0 to 1: up as sin² over `rise`, then steady. With no rise it is there at once.
def growth(t, rise):
    return 1.0 if t >= rise else np.sin(np.pi * t / (2.0 * rise)) ** 2


# How far a rigid wheel has turned by then, at α = 1: the growth, (1 − cos(πt / rise)) / 2, added up twice.
def turned(t, rise):
    if t < rise:
        return t ** 2 / 4.0 - rise ** 2 / (2.0 * np.pi ** 2) * (1.0 - np.cos(np.pi * t / rise))
    after = t - rise
    return rise ** 2 * (0.25 - 1.0 / np.pi ** 2) + rise / 2.0 * after + after ** 2 / 2.0


# A disc's I is M R² / 2. Read backwards it gives a jagged wheel a fair radius.
def radius_by_mass(body):
    positions, masses, _ = body
    return np.sqrt(2.0 * measure.moment_of_inertia(positions, masses) / np.sum(masses))


def crossing_time(body):
    return radius_by_mass(body) / V_SHEAR


def full_push(body, alpha):
    positions, masses, bonds = body
    rim = lattice.edge_particles(len(positions), bonds)
    return integrator.rim_push(positions, masses, rim, alpha * measure.moment_of_inertia(positions, masses))


# Spins a wheel up from rest. The push turns with the wheel, so it always points along the rim.
def spin_up(body, alpha, rise, until, c, every=SAMPLE_EVERY, switch_on_strain=None, label="spinning up"):
    positions, masses, bonds = body
    push = full_push(body, alpha)
    return runs.run_frames(positions, np.zeros_like(positions), masses, bonds, K, c, DT, until, every, label,
                           switch_on_strain=switch_on_strain,
                           outside_force=lambda t: rotate(growth(t, rise) * push, alpha * turned(t, rise)))


# A spin-up whose push grows over `rises` crossings, followed a few crossings more.
def follow(body, alpha, rises, c):
    crossing = crossing_time(body)
    return spin_up(body, alpha, rises * crossing, np.ceil((rises + HOLD) * crossing), c,
                   label=f"R = {radius_by_mass(body):.0f}, growing over {rises:g} crossings, c = {c:g}")


# The most any spring is stretched, at any moment.
def largest_stretch(body, alpha, rises, c):
    return np.max(follow(body, alpha, rises, c)["strains"])


def exact_strains(body, alpha):
    return predict.slow_spin_up_strains(*body, full_push(body, alpha), K)


# The same for a push too slow to make it wobble, solved without time steps.
def exact_stretch(body, alpha):
    return np.max(exact_strains(body, alpha))


# αR² / 3 for this wheel: what every bend below is a share of.
def smooth_stretch(body):
    return predict.smooth_disc_strain(ALPHA, radius_by_mass(body), K)


# A least-squares line through the logs: the power, and the factor in front.
def power_law(x, y):
    power, log_factor = np.polyfit(np.log(x), np.log(y), 1)
    return power, np.exp(log_factor)


# How bent the wheel is at each distance from the centre, once a gentle push is at full strength.
def bend_inside(body, strains):
    positions, _, bonds = body
    distances = np.linalg.norm(positions, axis=1)
    bend = measure.local_bend(len(positions), bonds, strains)
    R = radius_by_mass(body)
    fitted = (distances >= FIT_FROM * R) & (distances <= FIT_TO * R)
    power, _ = power_law(distances[fitted], bend[fitted])
    # The K in K α r² / v_T², with the power held at 2: least squares on the bend itself.
    squares = ALPHA * distances[fitted] ** 2 / V_SHEAR ** 2
    return {"distances": distances, "bend": bend, "power": power,
            "K": np.sum(squares * bend[fitted]) / np.sum(squares ** 2)}


def run_all():
    body = lattice.triangular_wheel(RADIUS)
    smooth = smooth_stretch(body)
    by_rise = {c: [follow(body, ALPHA, rises, c)["strains"] for rises in RISES] for c in (C_WEAK, 0.0)}
    sizes = [lattice.triangular_wheel(radius) for radius in RADII]
    simulated = [largest_stretch(wheel, ALPHA, GENTLE, C_WEAK) for wheel in sizes[:-1]]
    exact_sizes = [lattice.triangular_wheel(radius) for radius in EXACT_RADII]
    return {"body": body, "smooth": smooth, "exact": exact_stretch(body, ALPHA),
            "weak": np.array([np.max(strains) for strains in by_rise[C_WEAK]]),
            "none": np.array([np.max(strains) for strains in by_rise[0.0]]),
            "inside": bend_inside(body, by_rise[C_WEAK][-1][-1]),
            "inside_exact": bend_inside(body, exact_strains(body, ALPHA)),
            "R": np.array([radius_by_mass(wheel) for wheel in sizes]),
            "stretch": np.array(simulated + [np.max(by_rise[C_WEAK][-1])]),
            "stretch_exact": np.array([exact_stretch(wheel, ALPHA) for wheel in sizes]),
            "line_R": np.array([radius_by_mass(wheel) for wheel in exact_sizes]),
            "line_stretch": np.array([exact_stretch(wheel, ALPHA) for wheel in exact_sizes])}


def draw_inside(result):
    figure, axes = output.new_figure()
    inside, R = result["inside"], radius_by_mass(result["body"])
    r = np.linspace(0.0, inside["distances"].max(), 200)
    axes.plot(inside["distances"], inside["bend"] / ALPHA, color=output.SERIES[0], marker="o", markersize=4,
              alpha=0.5, linestyle="none", label="each particle of the wheel (simulated)")
    axes.plot(r, predict.smooth_disc_strain(1.0, r, K), color=output.TEXT, label="predicted: αr² / 8v² = ⅓ αr²",
              **output.PREDICTED_STYLE)
    axes.set_xlabel("distance r from the centre (spacings)", color=output.TEXT)
    axes.set_ylabel("how bent the wheel is there,\nstrain / α", color=output.TEXT)
    axes.set_title("Every ring drags along what is inside it, so the rim bends most", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=9, loc="upper left")
    output.add_settings_note(figure, f"A wheel of radius {R:.0f}, pushed evenly round its rim; the push grows over "
                                     f"{GENTLE:g} crossings (a crossing: rim to centre at the shear speed v).\nThe bend: "
                                     f"the shear strain its springs give each particle. The rim's particles lack "
                                     f"neighbours, so theirs scatters. Weak dashpots, c = {C_WEAK}.")
    return output.save_figure(figure, SIMULATION, "bend_inside", for_readme=True)


def draw_rises(result):
    figure, axes = output.new_figure()
    smooth, places = result["smooth"], np.arange(len(RISES))
    for name, colour, marker, label in (("none", output.SERIES[1], "s", "no dashpots (simulated)"),
                                        ("weak", output.SERIES[0], "o", f"weak dashpots, c = {C_WEAK} (simulated)")):
        axes.plot(places, result[name] / smooth, color=colour, marker=marker, markersize=7, label=label,
                  **output.MEASURED_STYLE)
    axes.axhline(result["exact"] / smooth, color=output.TEXT, linestyle=":", linewidth=1.6,
                 label="predicted for a slow push: this wheel, solved exactly")
    axes.axhline(1.0, color=output.TEXT, label="predicted for a slow push: a smooth disc, ⅓ αR²",
                 **output.PREDICTED_STYLE)
    axes.axhline(predict.briefs_strain(ALPHA, radius_by_mass(result["body"]), K) / smooth,
                 color=output.TEXT_SECONDARY, linestyle="-.", linewidth=1.4,
                 label="the brief's line, αR² / 2v² with the fastest sound (not a floor here)")
    axes.set_xticks(places, ["at once"] + [f"{rises:g}" for rises in RISES[1:]])
    axes.set_ylim(0.0, 2.4)
    axes.set_xlabel("how long the push takes to grow (crossings)", color=output.TEXT)
    axes.set_ylabel("the most any spring stretches\n(1 is ⅓ αR²)", color=output.TEXT)
    axes.set_title("A gentle push bends the wheel least, dashpots or not", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="upper right")
    output.add_settings_note(figure, f"A wheel of radius {radius_by_mass(result['body']):.0f}, pushed evenly round its "
                                     f"rim. A crossing: the time a shear wave takes from the rim to the centre, "
                                     f"{crossing_time(result['body']):.1f} √(m/k).")
    return output.save_figure(figure, SIMULATION, "gentle_and_sudden", for_readme=True)


def draw_sizes(result):
    figure, axes = output.new_figure()
    power, _ = power_law(result["R"], result["stretch"])
    R = np.linspace(result["line_R"][0], result["line_R"][-1], 200)
    axes.plot(result["R"], result["stretch"] / ALPHA, color=output.SERIES[0], marker="o", markersize=9, alpha=0.7,
              linestyle="none", label=f"simulated: grows as R to the power {power:.2f}")
    axes.plot(result["line_R"], result["line_stretch"] / ALPHA, color=output.TEXT, marker=".", linestyle=":",
              linewidth=1.2, label="predicted: each wheel, solved exactly")
    axes.plot(R, predict.smooth_disc_strain(1.0, R, K), color=output.TEXT, label="predicted: a smooth disc, ⅓ αR²",
              **output.PREDICTED_STYLE)
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.set_xticks([5, 10, 20], ["5", "10", "20"])
    axes.minorticks_off()
    axes.set_yticks([5, 10, 20, 50, 100], ["5", "10", "20", "50", "100"])
    axes.set_xlabel("the wheel's radius R (spacings)", color=output.TEXT)
    axes.set_ylabel("the most any spring stretches,\nstrain / α", color=output.TEXT)
    axes.set_title("Bigger wheels must bend more; small ones aren't smooth discs", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=9, loc="upper left")
    output.add_settings_note(figure, f"Pushed evenly round the rim, the push growing over {GENTLE:g} crossings; weak "
                                     f"dashpots, c = {C_WEAK}.\nR is the smooth disc's with the same mass and moment "
                                     f"of inertia.")
    return output.save_figure(figure, SIMULATION, "wheel_sizes", for_readme=True)


def write_csvs(result):
    folder = output.run_folder(SIMULATION)
    output.write_csv(folder / "bend_inside.csv", [
        ("r", "a", result["inside"]["distances"]), ("bend_simulated", "strain / alpha", result["inside"]["bend"] / ALPHA),
        ("bend_exact", "strain / alpha", result["inside_exact"]["bend"] / ALPHA),
        ("bend_smooth", "strain / alpha", predict.smooth_disc_strain(1.0, result["inside"]["distances"], K))])
    output.write_csv(folder / "gentle_and_sudden.csv", [
        ("rise", "crossings", RISES), ("stretch_weak_dashpots", "of alpha R^2 / 3", result["weak"] / result["smooth"]),
        ("stretch_no_dashpots", "of alpha R^2 / 3", result["none"] / result["smooth"]),
        ("stretch_exact_slow", "of alpha R^2 / 3", [result["exact"] / result["smooth"]] * len(RISES))])
    output.write_csv(folder / "wheel_sizes.csv", [
        ("R", "a", result["R"]), ("stretch_simulated", "strain / alpha", result["stretch"] / ALPHA),
        ("stretch_exact", "strain / alpha", result["stretch_exact"] / ALPHA),
        ("stretch_smooth", "strain / alpha", predict.smooth_disc_strain(1.0, result["R"], K))])


# Plain ASCII: the Windows console can't print Greek letters.
def report(result):
    print(f"inside, from {FIT_FROM} R to {FIT_TO} R: grows as r to the {result['inside']['power']:.3f} (exact solution "
          f"{result['inside_exact']['power']:.3f}, smooth disc 2); K = {result['inside']['K']:.4f} (exact solution "
          f"{result['inside_exact']['K']:.4f}, smooth disc 0.125)")
    for rises, weak, none in zip(RISES, result["weak"], result["none"]):
        print(f"growing over {rises:g} crossings: {weak / result['smooth']:.4f} of alpha R^2 / 3 with weak dashpots, "
              f"{none / result['smooth']:.4f} with none (slow, exact: {result['exact'] / result['smooth']:.4f})")
    for R, stretch, exact in zip(result["R"], result["stretch"], result["stretch_exact"]):
        smooth = predict.smooth_disc_strain(ALPHA, R, K)
        print(f"R = {R:.2f}: {stretch / smooth:.4f} of alpha R^2 / 3, exact {exact / smooth:.4f}")
    print(f"largest stretch grows as R to the {power_law(result['R'], result['stretch'])[0]:.3f} (exact solution "
          f"{power_law(result['R'], result['stretch_exact'])[0]:.3f}, smooth disc 2)")


# The lattice's three straight rows through the centre, as six spokes: bent, they show who lags behind.
def spokes(positions):
    angles = np.arctan2(positions[:, 1], positions[:, 0])
    distances = np.linalg.norm(positions, axis=1)
    return [[int(np.argmin(distances))]
            + [p for p in np.argsort(distances).tolist()
               if distances[p] > 0.5 and abs(np.angle(np.exp(1j * (angles[p] - n * np.pi / 3.0)))) < 1e-6]
            for n in range(6)]


# Both animated wheels: where each particle is drawn and how bent it is, in every frame.
def animated_runs(body):
    positions, masses, bonds = body
    crossing, smooth = crossing_time(body), smooth_stretch(body)
    drawn = []
    for rises in ANIMATED_RISES:
        run = spin_up(body, ALPHA, rises * crossing, np.ceil(ANIMATE_UNTIL * crossing), C_WEAK, every=FRAME_EVERY,
                      switch_on_strain=SWITCH_ON_SHARE * smooth, label=f"animated, growing over {rises:g} crossings")
        drawn.append({
            "times": run["times"] / crossing,
            "frames": np.array([output.magnified_positions(positions, frame, masses, MAGNIFY)
                                for frame in run["frames"]]),
            "bend": np.array([measure.local_bend(len(positions), bonds, strains) for strains in run["strains"]]) / smooth,
            "strength": np.array([growth(t, rises * crossing) for t in run["times"]])})
    return drawn


# The two wheels side by side, and the function that draws one frame of them.
def wheels_figure(body, drawn):
    figure, all_axes = output.pyplot.subplots(1, 2, figsize=(12.0, 7.0), dpi=100, layout="constrained")
    colours = LinearSegmentedColormap.from_list("bend", BEND_COLOURS)
    lines_through = spokes(body[0])
    artists = []
    reach = RADIUS + 2.0
    for axes, run, title in zip(all_axes, drawn, ("Pushed suddenly", f"Pushed gently: the push grows until "
                                                                     f"{ANIMATED_RISES[1]:g} crossings")):
        axes.set(xlim=(-reach, reach), ylim=(-reach, reach), aspect="equal")
        axes.set_axis_off()
        axes.set_title(title, loc="left", color=output.TEXT)
        dots = axes.scatter(*run["frames"][0].T, c=run["bend"][0], cmap=colours, vmin=0.0, vmax=1.2, s=95, linewidths=0)
        lines = [axes.plot([], [], color=output.SERIES[1], linewidth=2.0)[0] for _ in lines_through]
        readout = axes.text(0.5, -0.01, "", transform=axes.transAxes, ha="center", va="top", color=output.TEXT)
        artists.append((run, dots, lines, readout))
    bar = figure.colorbar(artists[0][1], ax=all_axes, shrink=0.6, pad=0.01)
    bar.set_label("how bent it is (1 is ⅓ αR²)", color=output.TEXT)
    clock = figure.suptitle("", x=0.01, ha="left", color=output.TEXT)
    output.add_settings_note(figure, f"Both are pushed evenly round the rim. The orange spokes start straight. Motion "
                                     f"drawn {MAGNIFY / 1e6:.0f} million times larger; the colours are true.\n"
                                     f"A crossing: the time a shear wave takes from the rim to the centre, "
                                     f"{crossing_time(body):.1f} √(m/k). Dashpots c = {C_WEAK}, each switching on "
                                     f"once its spring is strained by {SWITCH_ON_SHARE:g} of ⅓ αR² (picked by eye).")

    def draw(frame):
        for run, dots, lines, readout in artists:
            dots.set_offsets(run["frames"][frame])
            dots.set_array(run["bend"][frame])
            for line, particles in zip(lines, lines_through):
                line.set_data(*run["frames"][frame][particles].T)
            readout.set_text(f"push: {100 * run['strength'][frame]:.0f} % of full strength")
        clock.set_text(f"The rim starts turning first; the middle catches up.   {drawn[0]['times'][frame]:.1f} crossings")
    return figure, draw


def save_stills(figure, draw, times):
    for t in STILLS:
        draw(int(np.argmin(np.abs(times - t))))
        figure.savefig(output.run_folder(SIMULATION) / f"two_wheels_t{t:.1f}.png")


def animate(body):
    drawn = animated_runs(body)
    figure, draw = wheels_figure(body, drawn)
    save_stills(figure, draw, drawn[0]["times"])
    n_frames = len(drawn[0]["times"])
    movie = output.animation.FuncAnimation(figure, draw, frames=n_frames, blit=False)
    progress = start_progress(n_frames)
    return output.save_animation(movie, figure, SIMULATION, "two_wheels", FPS,
                                 progress_callback=lambda i, n: report_progress(progress, i + 1, "drawing"))


def main():
    result = run_all()
    write_csvs(result)
    report(result)
    print(f"wrote {draw_inside(result)}")
    print(f"wrote {draw_rises(result)}")
    print(f"wrote {draw_sizes(result)}")
    print(f"wrote {animate(result['body'])}")
    output.copy_to_readme(output.run_folder(SIMULATION) / f"two_wheels_t{README_STILL:.1f}.png",
                          output.README_FIGURES)


if __name__ == "__main__":
    main()
