"""Simulation 3, the stiffness sweep: simulation 2's rod and push, on ever stiffer springs (docs/SHOWING.md,
"Simulation 3"; README.md).

What it shows: the stiffer the rod, the sooner the push reaches its far end, and the final spin is J·d / I every time.
So infinite stiffness means "starts at once", never "doesn't start". How soon the far end calms down is the dashpots'
doing too: if they grow with the springs, it comes sooner in step; if they stay as they were, it hardly changes.

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/03_stiffness.py
Writes out/03_stiffness/: two figures, also copied to docs/figures/ for the README, and their CSVs.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import integrator, lattice, measure, modes, output, predict, runs  # noqa: E402

SIMULATION = "03_stiffness"

rod = runs.load_simulation("02_rod.py")
settling = runs.load_simulation("02_rod_settling.py")
arrival = runs.load_simulation("02_rod_arrival.py")

PUSH = rod.J_SMALL * rod.DIRECTION
C_SOFT = settling.C_SETTLE
# The time step and the time between samples at k = 1. Both shrink as 1 / √k, so every rod gets the same number of
# steps per swing.
DT = rod.DT
SAMPLE_EVERY = settling.SAMPLE_EVERY
# Four powers of ten in k, so two in the speed of sound.
STIFFNESSES = (1.0, 10.0, 100.0, 1000.0, 10000.0)
# With c fixed, a stiffer rod takes as long to settle in ever smaller steps: k = 100 alone would take over a minute.
FIXED_STIFFNESSES = (10.0, 30.0)
# The modes put these settled before 900.
FIXED_UNTIL = 950.0
# Where the modes' fixed-c line is worked out, and for how long: well past its spin-up times, at most 357. Closer
# together up to k = 100, where it has steps: which swing is the last outside the 10 % band changes there.
LINE_STIFFNESSES = tuple(10.0 ** (n / 12.0) for n in range(24)) + tuple(10.0 ** (2.0 + n / 4.0) for n in range(9))
LINE_UNTIL = 600.0
LINE_SAMPLE_EVERY = 2.0
# The arrival is read at simulation 2's thresholds; the figure draws this one, 1 % of the rigid rod's way.
DRAWN_THRESHOLD = arrival.THRESHOLDS.index(1e-2)


def rigid_omega(body, J):
    rest, masses, _ = body
    lever = rest[rod.PUSHED] - measure.centre_of_mass(rest, masses)
    return predict.omega_from_impulse(lever, J, measure.moment_of_inertia(rest, masses))


# Pushes a body and lets it settle: when its far end spun up, when it settled, and the far end's spin then, as a share
# of J·d / I.
def settle(body, J, far, k, c, until):
    rest, masses, bonds = body
    faster = np.sqrt(k)
    start = integrator.impulse(np.zeros_like(rest), masses, rod.PUSHED, J)
    run = runs.run_frames(rest, start, masses, bonds, k, c, DT / faster, until, SAMPLE_EVERY / faster,
                          f"k = {k:g}, c = {c:.4g}", joint_dashpots=True)
    times = run["times"]
    omega = measure.omegas(run["frames"], run["velocities"], masses, far) / rigid_omega(body, J)
    wobble = np.array([measure.wobble_energy(positions, velocities, masses)
                       for positions, velocities in zip(run["frames"], run["velocities"])])
    wait = modes.slowest_wobble_period(rest, masses, bonds, k) / 2.0
    settled = settling.settled_times(times, wobble, measure.kinetic_energy(start, masses), wait)
    return {"spun_up": measure.last_time_outside(times, omega, 1.0, settling.SPUN_UP_BAND),
            "settled": None if settled is None else settled[1],
            "omega_final": np.nan if settled is None else omega[times == settled[1]][0],
            "L_drift": np.max(np.abs(run["L"] / run["L"][0] - 1.0))}


def spun_up_from_modes(body, J, far, k, c, until, every):
    rest, masses, bonds = body
    start = integrator.impulse(np.zeros_like(rest), masses, rod.PUSHED, J)
    times = np.arange(0.0, until, every)
    omega = predict.omega_from_modes(rest, start, masses, bonds, k, c, times, far) / rigid_omega(body, J)
    return measure.last_time_outside(times, omega, 1.0, settling.SPUN_UP_BAND)


# When the far corner first moves, without dashpots, at each of simulation 2's thresholds: fractions of how far a rigid
# body's corner would have gone in one sound crossing. `crossing` is the softest body's.
def arrivals(body, J, corner, k, crossing):
    rest, masses, bonds = body
    faster = np.sqrt(k)
    start = integrator.impulse(np.zeros_like(rest), masses, rod.PUSHED, J)
    run = runs.run_frames(rest, start, masses, bonds, k, 0.0, DT / faster, 2.0 * crossing / faster, DT / faster,
                          f"arrival, k = {k:g}")
    moved = np.linalg.norm(run["frames"][:, corner] - rest[corner], axis=1)
    rigid_speed = np.linalg.norm(predict.rigid_velocities_after_impulse(rest, masses, rod.PUSHED, J)[corner])
    return np.array([arrival.first_time(run["times"], moved > threshold * rigid_speed * crossing / faster)
                     for threshold in arrival.THRESHOLDS])


def run_sweep():
    body = lattice.triangular_rod(rod.N_ALONG, rod.N_ACROSS)
    far = lattice.last_columns(rod.N_ALONG, rod.N_ACROSS, settling.FAR_COLUMNS)
    growing = [settle(body, PUSH, far, k, C_SOFT * np.sqrt(k), settling.UNTIL / np.sqrt(k)) for k in STIFFNESSES]
    # At k = 1 the two ways of choosing c are the same run.
    fixed = [growing[0]] + [settle(body, PUSH, far, k, C_SOFT, FIXED_UNTIL) for k in FIXED_STIFFNESSES]
    return {
        "growing": growing,
        "fixed": fixed,
        "arrivals": np.array([arrivals(body, PUSH, arrival.FAR_CORNER, k, rod.CROSSING) for k in STIFFNESSES]),
        "soft_from_modes": spun_up_from_modes(body, PUSH, far, 1.0, C_SOFT, LINE_UNTIL, SAMPLE_EVERY),
        "fixed_line": np.array([spun_up_from_modes(body, PUSH, far, k, C_SOFT, LINE_UNTIL,
                                                   LINE_SAMPLE_EVERY / np.sqrt(k)) for k in LINE_STIFFNESSES]),
    }


# The slope of a straight line through the points on log-log axes, by least squares.
def log_slope(x, y):
    return np.polyfit(np.log(x), np.log(y), 1)[0]


# With a real minus sign, as the figures' other text has.
def slope_text(x, y):
    return f"{log_slope(x, y):.3f}".replace("-", "−")


def column(results, name):
    return np.array([result[name] for result in results], dtype=float)


def settings_note():
    return (f"J = {rod.J_SMALL} on the lower left corner; k from 1 to {STIFFNESSES[-1]:,.0f}.\n"
            f"1 crossing of the softest rod = {rod.CROSSING:.1f} √(m/k): the time its fastest sound needs from end to end.")


def sound_speed_axis(axes):
    axes.set_xscale("log")
    axes.xaxis.set_major_formatter(lambda value, _: f"{value:g}")
    axes.set_xlabel("speed of sound (times the softest rod's)", color=output.TEXT)


def draw_times(sweep):
    figure, axes = output.new_figure()
    speeds, fixed_speeds = np.sqrt(STIFFNESSES), np.sqrt((1.0,) + FIXED_STIFFNESSES)
    growing = column(sweep["growing"], "spun_up") / rod.CROSSING
    arrived = sweep["arrivals"][:, DRAWN_THRESHOLD] / rod.CROSSING
    ends = np.array([speeds[0], speeds[-1]])
    axes.set_yscale("log")
    for x, line, colour, style in (
            (np.sqrt(LINE_STIFFNESSES), sweep["fixed_line"] / rod.CROSSING, output.SERIES[1], "--"),
            (ends, sweep["soft_from_modes"] / rod.CROSSING / ends, output.SERIES[0], "--"),
            (ends, 1.0 / ends, output.SERIES[2], "--")):
        axes.plot(x, line, color=colour, linestyle=style, linewidth=1.6)
    for x, points, colour, marker, label in (
            (fixed_speeds, column(sweep["fixed"], "spun_up") / rod.CROSSING, output.SERIES[1], "s",
             "far end spun up, same dashpots for every rod"),
            (speeds, growing, output.SERIES[0], "o",
             f"far end spun up, dashpots grow with the springs: slope {slope_text(speeds, growing)}"),
            (speeds, arrived, output.SERIES[2], "^",
             f"push first reaches the far end: slope {slope_text(speeds, arrived)}")):
        axes.plot(x, points, color=colour, marker=marker, markersize=7, linestyle="none", label=label)
    axes.plot([], [], color=output.TEXT, linestyle="--", label="predicted (the two falling lines: slope −1)")
    sound_speed_axis(axes)
    axes.yaxis.set_major_formatter(lambda value, _: f"{value:g}")
    axes.set_ylabel("time after the push\n(crossings of the softest rod)", color=output.TEXT)
    axes.set_title("Stiffer rods feel the push sooner; calming down takes dashpots too", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="lower left")
    output.add_settings_note(figure, f"{settings_note()}\nPoints: simulated. Spun up: within 10 % of J·d / I for "
                                     f"good. Dashpots: c = {C_SOFT:g}√k (growing) or {C_SOFT:g} (same).\nThe push's "
                                     f"arrival: no dashpots, read at 1 % of a rigid rod's movement.")
    return output.save_figure(figure, SIMULATION, "stiffness_times", for_readme=True)


def draw_omega(sweep):
    figure, axes = output.new_figure()
    axes.axhline(1.0, color=output.TEXT, label="J·d / I (predicted)", **output.PREDICTED_STYLE)
    axes.plot(np.sqrt(STIFFNESSES), column(sweep["growing"], "omega_final"), color=output.SERIES[0], marker="o",
              markersize=9, linestyle="none", label="dashpots grow with the springs (simulated)")
    axes.plot(np.sqrt((1.0,) + FIXED_STIFFNESSES), column(sweep["fixed"], "omega_final"), color=output.SERIES[1],
              marker="s", markersize=5, linestyle="none", label="same dashpots for every rod (simulated)")
    sound_speed_axis(axes)
    axes.set_ylim(0.0, 1.2)
    axes.set_ylabel("the far end's final spin (1 is J·d / I)", color=output.TEXT)
    finals = column(sweep["growing"] + sweep["fixed"], "omega_final")
    furthest = 100.0 * np.max(np.abs(finals - 1.0))
    axes.set_title(f"However stiff, every rod ends at the same spin, to {furthest:.2f} %", loc="left",
                   color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="lower left")
    output.add_settings_note(figure, settings_note())
    return output.save_figure(figure, SIMULATION, "stiffness_omega", for_readme=True)


# Plain ASCII: the Windows console can't print Greek letters.
def report(sweep):
    speeds = np.sqrt(STIFFNESSES)
    for name, stiffnesses in (("growing", STIFFNESSES), ("fixed", (1.0,) + FIXED_STIFFNESSES)):
        print(f"{name} dashpots:")
        for k, result in zip(stiffnesses, sweep[name]):
            print(f"  k = {k:g}: spun up {result['spun_up']:.3f}, settled {result['settled']}, final spin "
                  f"{result['omega_final']:.6f} of J d / I, L drift {result['L_drift']:.1e}")
    print(f"slope of the spin-up time, growing dashpots: {log_slope(speeds, column(sweep['growing'], 'spun_up')):.5f}, "
          f"predicted -1")
    print(f"from the modes: {sweep['soft_from_modes']} at k = 1; with fixed dashpots from "
          f"{sweep['fixed_line'].min():.1f} to {sweep['fixed_line'].max():.1f}, {sweep['fixed_line'][-1]:.1f} at k = "
          f"{LINE_STIFFNESSES[-1]:g}")
    for threshold, times in zip(arrival.THRESHOLDS, sweep["arrivals"].T):
        print(f"arrival at {100 * threshold:g} %: {times[0] / rod.CROSSING:.3f} crossings at k = 1, slope "
              f"{log_slope(speeds, times):.5f}, predicted -1")


def write_csvs(sweep):
    folder = output.run_folder(SIMULATION)
    rows = [(k, C_SOFT * np.sqrt(k), result) for k, result in zip(STIFFNESSES, sweep["growing"])]
    rows += [(k, C_SOFT, result) for k, result in zip(FIXED_STIFFNESSES, sweep["fixed"][1:])]
    results = [result for _, _, result in rows]
    # Every time is in the softest rod's unit, √(m/k) at k = 1.
    output.write_csv(folder / "settling.csv", [
        ("k", "softest k", [k for k, _, _ in rows]), ("c", "sqrt(k m) at k = 1", [c for _, c, _ in rows]),
        ("spun_up", "sqrt(m/k) at k = 1", column(results, "spun_up")),
        ("settled", "sqrt(m/k) at k = 1", column(results, "settled")),
        ("omega_final", "of J d / I", column(results, "omega_final"))])
    output.write_csv(folder / "arrival.csv", [("k", "softest k", STIFFNESSES)] + [
        (f"arrival_{threshold:g}", "sqrt(m/k) at k = 1", times)
        for threshold, times in zip(arrival.THRESHOLDS, sweep["arrivals"].T)])
    output.write_csv(folder / "fixed_dashpots_from_modes.csv", [
        ("k", "softest k", LINE_STIFFNESSES), ("spun_up", "sqrt(m/k) at k = 1", sweep["fixed_line"])])


def main():
    sweep = run_sweep()
    write_csvs(sweep)
    report(sweep)
    for path in (draw_times(sweep), draw_omega(sweep)):
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
