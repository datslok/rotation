"""Simulation 7, the train: how much a body must give while its far end can't know yet (docs/SHOWING.md, "Simulation 7").

What it shows: push a row of particles at one end. Its centre has to move at once, as Newton says, but the far end
can't move before the news arrives. So the row must be squeezed, by at least a ℓ / v² for a steady push. Dashpots that
carry the news ahead of the sound take that minimum away.

Run from the repo root: python -I tools/visible_run.py --timeout 200 sims/07_train.py
Writes out/07_train/: three figures and their CSVs, the animation and its own CSV, a few of its frames as PNGs.
The figures and one frame also go to docs/figures/ for the README and the simulation's page.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from rotation import lattice, measure, output, runs  # noqa: E402
from rotation.progress import report_progress, start_progress  # noqa: E402

# Its push that grows over a while and then stays, and its colours.
wheel = runs.load_simulation("07_wheel_strain.py")

SIMULATION = "07_train"

K = 1.0
DT = 0.05
# Sound along a row of unit masses and springs, 1 apart: √(k/m) spacings per unit of time. So a crossing, the time the
# news needs from one end to the other, is ℓ / v.
V = 1.0
# The whole row's acceleration, a = F / M, at the push's strongest. So small that nothing but the first order shows.
A = 1e-8

# The row for the push figure, and the ones for the length figure, in particles.
N = 40
LENGTHS = (10, 20, 40, 80, 160)
# The dashpot figure's row is short, so that strong dashpots reach its far end early.
N_LEAKY = 10
DASHPOTS = (0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0)
# A push that goes on against strong dashpots needs short steps: at c = 50 the spring beside it comes out 60 % too
# squeezed with dt = 0.05, and 0.1 % with this.
DT_LEAKY = 0.002
# From here on they are solved together (docs/research/INTEGRATOR.md, scheme D).
STRONG = 5.0

# "Rising" grows over this share of the crossing, and then stays.
RISE = 0.3
# Each push: its strength over one crossing (time from 0 to 1), and how far it would take a rigid row in that time, in
# units of a (ℓ / v)²: the strength added up twice.
PUSHES = {
    "sudden": (lambda s: 1.0, 1.0 / 2.0),
    "rising": (lambda s: wheel.growth(s, RISE), wheel.turned(1.0, RISE)),
    "fading": (lambda s: 1.0 - s, 1.0 / 3.0),
    "growing": (lambda s: s, 1.0 / 6.0),
}
PUSH_LABELS = ("sudden,\nthen steady", f"rising over {RISE:g}\nof a crossing", "sudden,\nthen fading away",
               "growing\nall the way")

# The animation: a train of this many wagons beside Newton's rigid one, pushed suddenly and steadily.
WAGONS = 30
ANIMATE_UNTIL = 2.5
FRAME_EVERY = 0.25
FPS = 25
# Drawn as if the least squeeze, a ℓ / v², were this share of the length, so the wagons never overlap.
DRAWN_SQUEEZE = 0.25
WAGON = 0.6
# The user's switching dashpots (docs/SHOWING.md): each comes on once its spring is strained by this share of a ℓ / v²,
# late enough to leave the front sharp.
SWITCH_ON_SHARE = 0.5
STILLS = (0.5, 0.9, 1.5, 2.0)
README_STILL = 0.9


# Pushes a row at its first particle and follows it for one crossing. Squeezes come back as shares of the least one,
# 2X / ℓ, with X how far the push would have taken a rigid row by then.
def first_crossing(n, push_name, c, dt=DT):
    positions, masses, bonds = lattice.straight_row(n)
    length = n - 1.0
    crossing = length / V
    strength, moved = PUSHES[push_name]
    force = np.zeros_like(positions)
    force[0, 0] = A * np.sum(masses)
    run = runs.run_frames(positions, np.zeros_like(positions), masses, bonds, K, c, dt, crossing, dt,
                          f"{n} particles, {push_name}, c = {c:g}", joint_dashpots=c >= STRONG,
                          outside_force=lambda t: strength(t / crossing) * force)
    X = moved * A * crossing ** 2
    least = 2.0 * X / length
    at_end = run["frames"][-1] - positions
    return {"X": X, "centre": measure.centre_of_mass(at_end, masses)[0], "far_share": at_end[-1, 0] / X,
            "largest": np.max(-run["strains"]) / least, "average": np.mean(-run["strains"][-1]) / least}


# The largest squeeze in a smooth elastic row, as a share of the least: it is at the pushed end, a ℓ / v² when the push
# is at its strongest (docs/research/MINIMUM_STRAIN.md, route C), against 2X / ℓ.
def smooth_over_least(push_name):
    strength, moved = PUSHES[push_name]
    strongest = max(strength(s) for s in np.linspace(0.0, 1.0, 101))
    return strongest / (2.0 * moved)


def run_all():
    by_length = [first_crossing(n, "sudden", 0.0) for n in LENGTHS]
    return {"by_length": by_length,
            "by_push": [by_length[LENGTHS.index(N)] if name == "sudden" else first_crossing(N, name, 0.0)
                        for name in PUSHES],
            "by_dashpot": [first_crossing(N_LEAKY, "sudden", c, DT_LEAKY) for c in DASHPOTS]}


def column(results, name):
    return np.array([result[name] for result in results])


def draw_lengths(results):
    figure, axes = output.new_figure()
    lengths = np.array(LENGTHS) - 1.0
    axes.plot(lengths, column(results, "largest"), color=output.SERIES[1], marker="s", markersize=7,
              label="the most squeezed spring (simulated)", **output.MEASURED_STYLE)
    axes.plot(lengths, column(results, "average"), color=output.SERIES[0], marker="o", markersize=7,
              label="the average spring, when the news arrives (simulated)", **output.MEASURED_STYLE)
    axes.axhline(1.0, color=output.TEXT, label="predicted: the least the worst spring can be squeezed, aℓ / v²",
                 **output.PREDICTED_STYLE)
    axes.axhline(0.5, color=output.TEXT_SECONDARY, linestyle="-.", linewidth=1.4,
                 label="the brief's first bound, aℓ / 2v²: true, but half of what it could be")
    axes.set_xscale("log")
    axes.set_xticks([10, 20, 40, 80, 160], ["10", "20", "40", "80", "160"])
    axes.minorticks_off()
    axes.set_ylim(0.0, 2.2)
    axes.set_xlabel("the train's length ℓ (spacings)", color=output.TEXT)
    axes.set_ylabel("squeeze (1 is aℓ / v²)", color=output.TEXT)
    axes.set_title("While its far end can't know yet, a train must be squeezed", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="upper right")
    output.add_settings_note(figure, "A row of particles pushed at one end, suddenly and then steadily, until the sound "
                                     "reaches the other end. No dashpots.\na is the whole train's acceleration, v the "
                                     "speed of sound. The worst spring is above the line as a lattice rings behind a "
                                     "sharp front.")
    return output.save_figure(figure, SIMULATION, "train_lengths", for_readme=True)


def draw_pushes(results):
    figure, axes = output.new_figure()
    places = np.arange(len(PUSHES))
    axes.bar(places, column(results, "largest"), width=0.5, color=output.SERIES[0],
             label="the most squeezed spring (simulated)")
    axes.hlines([smooth_over_least(name) for name in PUSHES], places - 0.35, places + 0.35, color=output.SERIES[1],
                linestyle=":", linewidth=2.4, label="predicted: a smooth elastic row")
    axes.axhline(1.0, color=output.TEXT, label="predicted: the least possible, if no news outruns the sound",
                 **output.PREDICTED_STYLE)
    axes.set_xticks(places, PUSH_LABELS)
    axes.set_ylim(0.0, 3.6)
    axes.set_ylabel("largest squeeze\n(1 is the least, 2X / ℓ)", color=output.TEXT)
    axes.set_title("However you push, the squeeze stays above the minimum", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=9, loc="upper left")
    output.add_settings_note(figure, f"A row of {N} particles pushed at one end, until the sound reaches the other end. "
                                     f"No dashpots.\nX is how far each push has moved the train's centre by then, so "
                                     f"every push has a minimum of its own.")
    return output.save_figure(figure, SIMULATION, "train_pushes", for_readme=True)


def draw_dashpots(results):
    figure, axes = output.new_figure()
    places, far = np.arange(len(DASHPOTS)), column(results, "far_share")
    axes.plot(places, column(results, "largest"), color=output.SERIES[0], marker="o", markersize=7,
              label="the most squeezed spring (simulated)", **output.MEASURED_STYLE)
    axes.plot(places, far, color=output.SERIES[1], marker="s", markersize=7,
              label="how far the far end has moved already, as a share of X (simulated)", **output.MEASURED_STYLE)
    axes.axhline(1.0, color=output.TEXT, label="predicted: the least, if no news outruns the sound",
                 **output.PREDICTED_STYLE)
    axes.plot(places, 1.0 - far, color=output.TEXT, linestyle=":", linewidth=1.6,
              label="predicted: the least, given how far the far end has moved")
    axes.set_xticks(places, [f"{c:g}" for c in DASHPOTS])
    axes.set_ylim(0.0, 2.2)
    axes.set_xlabel("strength of the dashpots, c", color=output.TEXT)
    axes.set_ylabel("largest squeeze\n(1 is the least, aℓ / v²)", color=output.TEXT)
    axes.set_title("Let the news outrun the sound, and the minimum is gone", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="upper right")
    output.add_settings_note(figure, f"A row of {N_LEAKY} particles pushed at one end, suddenly and then steadily, until "
                                     f"the sound reaches the other end.\nA dashpot acts at once between neighbours, so "
                                     f"strong ones pass the push along ahead of the sound.\nX is how far the train's "
                                     f"centre has moved.")
    return output.save_figure(figure, SIMULATION, "train_dashpots", for_readme=True)


def write_csvs(result):
    folder = output.run_folder(SIMULATION)
    for name, results, first in (
            ("train_lengths", result["by_length"], [("length", "a", np.array(LENGTHS) - 1.0)]),
            ("train_pushes", result["by_push"],
             [("push", "sudden rising fading growing", range(len(PUSHES))),
              ("largest_smooth_row", "of 2X / l", [smooth_over_least(name) for name in PUSHES])]),
            ("train_dashpots", result["by_dashpot"], [("c", "sqrt(k m)", DASHPOTS)])):
        output.write_csv(folder / f"{name}.csv", first + [
            ("largest", "of 2X / l", column(results, "largest")), ("average", "of 2X / l", column(results, "average")),
            ("far_end_moved", "of X", column(results, "far_share")),
            ("centre_moved", "of X", column(results, "centre") / column(results, "X"))])


# Plain ASCII: the Windows console can't print Greek letters.
def report(result):
    cases = ([(f"{n} particles, sudden, no dashpots", 1.0) for n in LENGTHS]
             + [(f"{N} particles, {name}, no dashpots", smooth_over_least(name)) for name in PUSHES]
             + [(f"{N_LEAKY} particles, sudden, c = {c:g}", 1.0) for c in DASHPOTS])
    for (name, smooth), found in zip(cases, result["by_length"] + result["by_push"] + result["by_dashpot"]):
        print(f"{name}: largest squeeze {found['largest']:.4f} of the least (smooth row {smooth:.4f}), average "
              f"{found['average']:.4f}, far end moved {found['far_share']:.4f} of X, centre "
              f"{found['centre'] / found['X']:.6f} of X")


# The simulated train's and the rigid one's wagons in every frame, drawn along a line, with the squeeze at each wagon.
def animated_trains():
    positions, masses, bonds = lattice.straight_row(WAGONS)
    length = WAGONS - 1.0
    crossing, least = length / V, A * length / V ** 2
    force = np.zeros_like(positions)
    force[0, 0] = A * np.sum(masses)
    until = FRAME_EVERY * np.floor(ANIMATE_UNTIL * crossing / FRAME_EVERY)
    run = runs.run_frames(positions, np.zeros_like(positions), masses, bonds, K, wheel.C_WEAK, DT, until, FRAME_EVERY,
                          "animated", switch_on_strain=SWITCH_ON_SHARE * least, outside_force=lambda t: force)
    rest, magnify = positions[:, 0], DRAWN_SQUEEZE / least
    moved = run["frames"][:, :, 0] - rest
    rigid_moved = np.repeat(A * run["times"][:, None] ** 2 / 2.0, WAGONS, axis=1)
    squeezes = -run["strains"] / least
    # Each wagon's is the mean of its two couplings', an end wagon's its only one's.
    padded = np.concatenate([squeezes[:, :1], squeezes, squeezes[:, -1:]], axis=1)
    return {"times": run["times"] / crossing, "magnify": magnify, "train": rest + magnify * moved,
            "rigid": rest + magnify * rigid_moved, "squeeze": (padded[:, 1:] + padded[:, :-1]) / 2.0,
            "centre": moved.mean(axis=1), "rigid_centre": rigid_moved[:, 0], "far_end": moved[:, -1]}


def wagon_boxes(centres):
    half = WAGON / 2.0
    corners = np.array([[-half, -half], [half, -half], [half, half], [-half, half]])
    return corners[None, :, :] + np.stack([centres, np.zeros_like(centres)], axis=1)[:, None, :]


# Newton's train above the simulated one, and the function that draws one frame of them.
def trains_figure(drawn):
    figure, all_axes = output.pyplot.subplots(2, 1, figsize=(12.0, 3.8), dpi=100, layout="constrained")
    colours = LinearSegmentedColormap.from_list("squeeze", wheel.BEND_COLOURS)
    right = max(drawn["train"].max(), drawn["rigid"].max()) + 1.0
    artists = []
    for axes, name, title in zip(all_axes, ("rigid", "train"),
                                 ("Newton's rigid train (from his formula): every wagon knows at once",
                                  "A train of springs (simulated): the news travels at the speed of sound")):
        axes.set(xlim=(-2.5, right), ylim=(-1.3, 1.3), aspect="equal")
        axes.set_axis_off()
        axes.set_title(title, loc="left", color=output.TEXT, fontsize=10)
        couplings, = axes.plot([], [], color=output.TEXT_SECONDARY, linewidth=1.5, zorder=1)
        wagons = PolyCollection([], cmap=colours, edgecolors=output.TEXT_SECONDARY, linewidths=0.8, zorder=2)
        wagons.set_clim(0.0, 1.2)
        axes.add_collection(wagons)
        centre = axes.axvline(0.0, color=output.SERIES[1], linewidth=2.0, zorder=3)
        arrow = axes.annotate("", xy=(0.0, 0.0), xytext=(-2.0, 0.0), arrowprops={"arrowstyle": "-|>", "lw": 2.0})
        artists.append((name, couplings, wagons, centre, arrow))
    front = all_axes[1].axvline(0.0, color=output.TEXT, linestyle=":", linewidth=1.6, zorder=3)
    bar = figure.colorbar(artists[0][2], ax=all_axes, shrink=0.8, pad=0.01)
    bar.set_label("squeeze (1 is aℓ / v²)", color=output.TEXT)
    clock = figure.suptitle("", x=0.01, ha="left", color=output.TEXT)
    output.add_settings_note(figure, f"Both get the same steady push from behind. Orange: each train's centre of mass. "
                                     f"Dotted: how far the sound has got. Motion drawn {drawn['magnify']:.1e} times "
                                     f"larger.\nA crossing: the time the sound takes from end to end, "
                                     f"{(WAGONS - 1) / V:g} √(m/k). Dashpots c = {wheel.C_WEAK}, each switching on once "
                                     f"its spring is strained by {SWITCH_ON_SHARE:g} of aℓ / v² (picked by eye).")

    def draw(frame):
        for name, couplings, wagons, centre, arrow in artists:
            places = drawn[name][frame]
            couplings.set_data(places, np.zeros_like(places))
            wagons.set_verts(wagon_boxes(places))
            wagons.set_array(drawn["squeeze"][frame] if name == "train" else np.zeros(WAGONS))
            centre.set_xdata([np.mean(places)] * 2)
            arrow.xy = (places[0] - WAGON / 2.0, 0.0)
            arrow.set_position((places[0] - 2.0, 0.0))
        t = drawn["times"][frame]
        front.set_visible(bool(t <= 1.0))
        front.set_xdata([t * (WAGONS - 1.0)] * 2)
        clock.set_text(f"The centre must move at once, the front wagon can't: so the train is squeezed.   "
                       f"{t:.1f} crossings")
    return figure, draw


def animate():
    drawn = animated_trains()
    output.write_csv(output.run_folder(SIMULATION) / "train.csv", [
        ("t", "crossings", drawn["times"]), ("centre_moved", "a", drawn["centre"]),
        ("rigid_train_moved", "a", drawn["rigid_centre"]), ("front_wagon_moved", "a", drawn["far_end"])])
    figure, draw = trains_figure(drawn)
    for t in STILLS:
        draw(int(np.argmin(np.abs(drawn["times"] - t))))
        figure.savefig(output.run_folder(SIMULATION) / f"train_t{t:.1f}.png")
    n_frames = len(drawn["times"])
    movie = output.animation.FuncAnimation(figure, draw, frames=n_frames, blit=False)
    progress = start_progress(n_frames)
    return output.save_animation(movie, figure, SIMULATION, "train", FPS,
                                 progress_callback=lambda i, n: report_progress(progress, i + 1, "drawing"))


def main():
    result = run_all()
    write_csvs(result)
    report(result)
    print(f"wrote {draw_lengths(result['by_length'])}")
    print(f"wrote {draw_pushes(result['by_push'])}")
    print(f"wrote {draw_dashpots(result['by_dashpot'])}")
    print(f"wrote {animate()}")
    output.copy_to_readme(output.run_folder(SIMULATION) / f"train_t{README_STILL:.1f}.png", output.README_FIGURES)


if __name__ == "__main__":
    main()
