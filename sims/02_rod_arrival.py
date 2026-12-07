"""Simulation 2's arrival: when the far end first moves, and when the far half gets its angular momentum
(docs/SHOWING.md, "the turning comes late").

What it shows: the rod has all the push's angular momentum at once, but passing it along takes time. The far end's
first whisper comes at about the speed of sound; the far half's share of the turning comes several times later, with
the bending wave.

Run from the repo root: python -I tools/visible_run.py --timeout 120 sims/02_rod_arrival.py
Writes out/02_rod_arrival/: two figures and their CSVs; the far half's share also goes to docs/figures/ for the README.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import measure, output, predict, runs  # noqa: E402

SIMULATION = "02_rod_arrival"

rod = runs.load_simulation("02_rod.py")

# The far end's first motion is timed without dashpots, which smear the front; the usual ones are drawn beside it.
C_NONE = 0.0
ARRIVAL_UNTIL = 60.0
SAMPLE_EVERY = 0.05
# The top right corner, the farthest particle from the push.
FAR_CORNER = rod.N_ALONG * rod.N_ACROSS - 1
# "Moved" means this fraction of how far Newton's rigid rod would have moved its far corner in one sound crossing.
# Several, as the arrival depends on which is chosen.
THRESHOLDS = (1e-6, 1e-4, 1e-2, 1e-1)
# One slowest bending wobble, to show the far half's share swing about its settled value.
SHARE_UNTIL = rod.ANIMATE_UNTIL
SHARE_EVERY = 0.25
SHARE_MARKS = (0.01, 0.1, 0.5, 1.0)


def first_time(times, reached):
    return times[np.argmax(reached)] if np.any(reached) else np.nan


# The far corner's distance from where it rested, with and without dashpots, and for Newton's rigid rod.
def run_arrival():
    none = rod.run_wave(rod.J_SMALL, C_NONE, ARRIVAL_UNTIL, SAMPLE_EVERY, "no dashpots")
    damped = rod.run_wave(rod.J_SMALL, rod.C_WAVE, ARRIVAL_UNTIL, SAMPLE_EVERY, "with dashpots")
    rest, masses = none["rest"], none["masses"]
    velocities = predict.rigid_velocities_after_impulse(rest, masses, rod.PUSHED, rod.J_SMALL * rod.DIRECTION)
    newton = np.linalg.norm(velocities[FAR_CORNER]) * none["times"]
    scale = np.linalg.norm(velocities[FAR_CORNER]) * rod.CROSSING
    moved = {name: np.linalg.norm(wave["frames"][:, FAR_CORNER] - rest[FAR_CORNER], axis=1) / scale
             for name, wave in (("none", none), ("damped", damped))}
    return {"crossings": none["times"] / rod.CROSSING, "newton": newton / scale} | moved


# The far half's part of the push's angular momentum, about the point where the rod's centre rested. A fixed point, so
# a half at rest has none.
def run_share():
    wave = rod.run_wave(rod.J_SMALL, rod.C_WAVE, SHARE_UNTIL, SHARE_EVERY, "angular momentum")
    rest, masses = wave["rest"], wave["masses"]
    J = rod.J_SMALL * rod.DIRECTION
    centre = measure.centre_of_mass(rest, masses)
    far = rest[:, 0] > centre[0]
    total = predict.omega_from_impulse(rest[rod.PUSHED] - centre, J, 1.0)

    def share(positions, velocities, chosen):
        return measure.angular_momentum_about(centre, positions[chosen], velocities[chosen], masses[chosen]) / total

    motion = list(zip(wave["frames"], wave["velocities"]))
    rigid = predict.rigid_velocities_after_impulse(rest, masses, rod.PUSHED, J)
    return {"crossings": wave["times"] / rod.CROSSING,
            "far_half": np.array([share(positions, velocities, far) for positions, velocities in motion]),
            "whole": np.array([share(positions, velocities, slice(None)) for positions, velocities in motion]),
            "rigid": share(rest, rigid, far)}


def draw_arrival(arrival):
    figure, axes = output.new_figure()
    seen = arrival["crossings"] > 0.0
    for name, label, colour, style in (
            ("newton", "Newton's rigid rod (predicted): moves at once", output.SERIES[2], output.PREDICTED_STYLE),
            ("none", "springs, no dashpots (simulated)", output.SERIES[0], output.MEASURED_STYLE),
            ("damped", f"springs, dashpots c = {rod.C_WAVE} (simulated)", output.SERIES[1], output.MEASURED_STYLE)):
        axes.semilogy(arrival["crossings"][seen], 100.0 * arrival[name][seen], color=colour, label=label, **style)
    axes.axvline(1.0, color=output.TEXT_SECONDARY, linestyle=":",
                 label="the sound front reaches the far end (predicted)")
    axes.set_ylim(1e-6, 1e3)
    axes.yaxis.set_major_formatter(lambda percent, _: f"{percent:.6f}".rstrip("0").rstrip("."))
    axes.set_xlabel("time since the push (sound crossings)", color=output.TEXT)
    axes.set_ylabel("how far the far corner has moved\n(% of Newton's rigid rod at 1 crossing)", color=output.TEXT)
    axes.set_title("The far end's first whisper comes at about the speed of sound", loc="left", color=output.TEXT)
    axes.legend(framealpha=1.0, edgecolor="white", fontsize=8, loc="lower right")
    output.add_settings_note(figure, f"J = {rod.J_SMALL} on the lower left corner. {rod.CROSSING_NOTE}")
    return output.save_figure(figure, SIMULATION, "far_end_arrival")


def draw_share(share):
    figure, axes = output.new_figure()
    axes.plot(share["crossings"], 100.0 * share["whole"], color=output.SERIES[1], label="the whole rod (simulated)",
              **output.MEASURED_STYLE)
    axes.plot(share["crossings"], 100.0 * share["far_half"], color=output.SERIES[0], label="the far half (simulated)",
              **output.MEASURED_STYLE)
    axes.axhline(100.0 * share["rigid"], color=output.SERIES[0], label="the far half of Newton's rigid rod (predicted)",
                 **output.PREDICTED_STYLE)
    axes.axvline(0.5, color=output.TEXT_SECONDARY, linestyle=":", label="the sound front passes the middle (predicted)")
    axes.set_xlim(0.0, share["crossings"][-1])
    axes.set_ylim(-10.0, 110.0)
    axes.set_xlabel("time since the push (sound crossings)", color=output.TEXT)
    axes.set_ylabel("share of the push's angular momentum (%)", color=output.TEXT)
    axes.set_title("The rod gets it all at once; its far half gets its share late", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(1.0, 0.92))
    output.add_settings_note(figure, f"J = {rod.J_SMALL} on the lower left corner, c = {rod.C_WAVE}. Angular momentum "
                                     f"about the point where the centre rested.\nIt overshoots and swings as the rod "
                                     f"keeps bending back and forth.\n{rod.CROSSING_NOTE}")
    return output.save_figure(figure, SIMULATION, "far_half_share", for_readme=True)


# Plain ASCII: the Windows console can't print Greek letters.
def report(arrival, share):
    print("the far corner's first motion, in sound crossings (predicted 1):")
    for threshold in THRESHOLDS:
        none, damped = (first_time(arrival["crossings"], arrival[name] > threshold) for name in ("none", "damped"))
        print(f"  {100.0 * threshold:g} % of Newton's: no dashpots {none:.3f}, c = {rod.C_WAVE} {damped:.3f}")
    print(f"the far half's share: Newton's rigid rod {100.0 * share['rigid']:.1f} %; sound passes the middle at 0.5")
    for mark in SHARE_MARKS:
        reached = first_time(share["crossings"], share["far_half"] > mark * share["rigid"])
        print(f"  {100.0 * mark:g} % of that at {reached:.2f}")
    lowest = np.argmin(share["far_half"][share["crossings"] < 2.0])
    largest = np.argmax(share["far_half"])
    for what, at in (("first the wrong way", lowest), ("largest", largest)):
        print(f"  {what}: {100.0 * share['far_half'][at]:.1f} % at {share['crossings'][at]:.2f}")
    print(f"the whole rod's share: off 100 % by at most {100.0 * np.max(np.abs(share['whole'] - 1.0)):.1e} %")


def main():
    arrival, share = run_arrival(), run_share()
    folder = output.run_folder(SIMULATION)
    output.write_csv(folder / "far_end_arrival.csv", [
        ("t", "sound crossings", arrival["crossings"]),
        ("moved_newton", "of Newton's at 1 crossing", arrival["newton"]),
        ("moved_no_dashpots", "of Newton's at 1 crossing", arrival["none"]),
        ("moved_dashpots", "of Newton's at 1 crossing", arrival["damped"])])
    output.write_csv(folder / "far_half_share.csv", [
        ("t", "sound crossings", share["crossings"]), ("L_far_half", "of J d", share["far_half"]),
        ("L_whole", "of J d", share["whole"])])
    report(arrival, share)
    for path in (draw_arrival(arrival), draw_share(share)):
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
