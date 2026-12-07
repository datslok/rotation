"""Simulation 5, slow and fast forces: simulation 2's rod and the same total push, given quickly or slowly
(docs/SHOWING.md, "Simulation 5"; docs/simulations/SLOW_AND_FAST.md).

What it shows: τ = Iα says how the rod's far end turns only when the force changes slowly next to the rod's own bending.
A smooth push 10 times slower is followed 100 times better. One switched on and off is followed only 10 times better:
however long it lasts, it starts and stops with a jolt.

Run from the repo root: python -I tools/visible_run.py --timeout 400 sims/05_slow_and_fast.py
Writes out/05_slow_and_fast/: two figures and their CSVs, the animation and a few of its frames as PNGs. The figures and
one frame also go to docs/figures/ for the README and the simulation's page.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import integrator, lattice, measure, modes, output, panels, predict, runs  # noqa: E402

SIMULATION = "05_slow_and_fast"

rod = runs.load_simulation("02_rod.py")
settling = runs.load_simulation("02_rod_settling.py")
stiffness = runs.load_simulation("03_stiffness.py")

# How long the simulated pushes last, in bends: periods of the rod's slowest bending wobble.
DURATIONS = (0.1, 0.3, 1.0, 3.0, 10.0)
# The predicted lines go on past them, as a push of 100 bends would take minutes to simulate.
LINE_DURATIONS = tuple(10.0 ** (n / 8.0) for n in range(-8, 17))
# Slopes are read from here on: faster pushes are still whipping the far end about.
SLOPE_FROM = 3.0
# The smooth pushes whose spins are drawn: fast, medium, slow.
DRAWN_DURATIONS = (0.3, 1.0, 10.0)

# The animation's slow push, in bends, and its clock.
ANIMATED_DURATION = 3.0
ANIMATE_UNTIL = 1100.0
FRAME_EVERY = 4.0
FPS = 15
STILLS = (0.0, 100.0, 480.0, 960.0)
# The slow push is at its strongest, halfway.
README_STILL = 480.0
ARROW_LENGTH = 4.0


# The force at time t of a push of total 1 lasting `duration`: 2 sin²(πt / duration) / duration, up and down gently.
def smooth(t, duration):
    return 2.0 * np.sin(np.pi * t / duration) ** 2 / duration if t < duration else 0.0


# The same total at full strength throughout. Where it stops it counts half, the mean of on and off (runs.run_frames);
# a run starts just after it is switched on.
def switched(t, duration):
    if np.isclose(t, duration):
        return 0.5 / duration
    return 1.0 / duration if t < duration else 0.0


# The same two as sums of size · exp(rate · t), which is how the modes take them: sin² is (1 − cos) / 2.
def smooth_terms(duration):
    rate = 2j * np.pi / duration
    return ((1.0 / duration, 0.0), (-0.5 / duration, rate), (-0.5 / duration, -rate))


def switched_terms(duration):
    return ((1.0 / duration, 0.0),)


SHAPES = {"smooth": smooth, "switched": switched}
TERMS = {"smooth": smooth_terms, "switched": switched_terms}


# Every particle's force as a function of time: all of it on the corner, straight up.
def corner_force(body, J, shape, duration):
    def force(t):
        outside = np.zeros_like(body[0])
        outside[rod.PUSHED] = J * SHAPES[shape](t, duration) * rod.DIRECTION
        return outside
    return force


# Pushes the corner for `duration`, then waits `tail` more. The far end's spin, and Newton's, are shares of the final
# J·d / I. Newton's is the torque so far over I. That is L / I: L is the torque added up, at the lever arm of each
# moment, which the start's would miss by as much as the error measured here, as the rod turns while it is pushed.
def push(body, J, far, shape, duration, c, tail):
    rest, masses, bonds = body
    # The shapes deliver exactly J when the push ends on a step.
    duration = round(duration / rod.DT) * rod.DT
    run = runs.run_frames(rest, np.zeros_like(rest), masses, bonds, rod.K, c, rod.DT, duration + tail,
                          settling.SAMPLE_EVERY, f"{shape} push lasting {duration:.0f}", joint_dashpots=True,
                          outside_force=corner_force(body, J, shape, duration))
    final = stiffness.rigid_omega(body, J * rod.DIRECTION)
    return {"times": run["times"], "duration": duration,
            "omega_far": measure.omegas(run["frames"], run["velocities"], masses, far) / final,
            "omega_newton": measure.omegas(run["frames"], run["velocities"], masses, slice(None)) / final}


# The far end's spin minus Newton's, from the modes, as a share of the final one.
def gap_from_modes(body, far, shape, duration, c, times):
    rest, masses, bonds = body
    force = np.zeros_like(rest)
    force[rod.PUSHED] = rod.DIRECTION
    gap = predict.spin_gap_from_modes(rest, force, masses, bonds, rod.K, c, times, far, TERMS[shape](duration),
                                      duration)
    return gap / stiffness.rigid_omega(body, rod.DIRECTION)


# The error of τ = Iα, as the user chose it (docs/METHOD.md): the far end's furthest from Newton's spin at any moment.
def largest_gap(run):
    return np.max(np.abs(run["omega_far"] - run["omega_newton"]))


# The same from the modes, looking closely just after the push starts and just after it ends, where a jolt peaks.
def largest_gap_from_modes(body, far, shape, duration, c, bend):
    times = np.unique(np.concatenate([np.linspace(0.0, bend, 600), np.linspace(0.0, duration, 300),
                                      np.linspace(duration, duration + bend, 600)]))
    return np.max(np.abs(gap_from_modes(body, far, shape, duration, c, times)))


def run_pushes(body, bend):
    far = lattice.last_columns(rod.N_ALONG, rod.N_ACROSS, settling.FAR_COLUMNS)
    result = {"far": far}
    for shape in SHAPES:
        pushes = [push(body, rod.J_SMALL, far, shape, bends * bend, settling.C_SETTLE, bend) for bends in DURATIONS]
        result[shape] = {
            "pushes": pushes,
            "simulated": np.array([largest_gap(run) for run in pushes]),
            "predicted": np.array([largest_gap_from_modes(body, far, shape, run["duration"], settling.C_SETTLE, bend)
                                   for run in pushes]),
            "line": np.array([largest_gap_from_modes(body, far, shape, bends * bend, settling.C_SETTLE, bend)
                              for bends in LINE_DURATIONS])}
    return result


def slopes(result, shape):
    durations, line = np.array(DURATIONS), np.array(LINE_DURATIONS)
    slow, line_slow = durations >= SLOPE_FROM, line >= DURATIONS[-1]
    return (stiffness.log_slope(durations[slow], result[shape]["simulated"][slow]),
            stiffness.log_slope(durations[slow], result[shape]["predicted"][slow]),
            stiffness.log_slope(line[line_slow], result[shape]["line"][line_slow]))


def settings_note(bend):
    return (f"The same total push each time, J = {rod.J_SMALL} straight up on the lower left corner; strong dashpots, "
            f"c = {settling.C_SETTLE:g}.\n1 bend = {bend:.0f} √(m/k): one period of the rod's slowest bending wobble. "
            f"The far end: its last {settling.FAR_COLUMNS} columns.")


def draw_error(result, bend):
    figure, axes = output.new_figure()
    for shape, colour, marker, label in (("switched", output.SERIES[1], "s", "switched on and off"),
                                         ("smooth", output.SERIES[0], "o", "smooth")):
        slope = f"{slopes(result, shape)[0]:.2f}".replace("-", "−")
        axes.plot(LINE_DURATIONS, 100.0 * result[shape]["line"], color=colour, **output.PREDICTED_STYLE)
        axes.plot(DURATIONS, 100.0 * result[shape]["simulated"], color=colour, marker=marker, markersize=7,
                  linestyle="none",
                  label=f"{label} (simulated): slope {slope} from {SLOPE_FROM:g} to {DURATIONS[-1]:g}")
    axes.plot([], [], color=output.TEXT, label="predicted from the modes, towards slopes −1 and −2",
              **output.PREDICTED_STYLE)
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.xaxis.set_major_formatter(lambda value, _: f"{value:g}")
    axes.yaxis.set_major_formatter(lambda value, _: f"{value:g}")
    axes.set_xlabel("how long the push lasts (bends)", color=output.TEXT)
    axes.set_ylabel("error of τ = Iα at the far end\n(% of the final spin)", color=output.TEXT)
    axes.set_title("τ = Iα needs a force that changes slowly, not just one that lasts", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="lower left")
    output.add_settings_note(figure, f"{settings_note(bend)}\nThe error: the largest gap at any moment between the far "
                                     f"end's spin and the one τ = Iα gives.")
    return output.save_figure(figure, SIMULATION, "torque_error", for_readme=True)


def drawn_pushes(result):
    return [result["smooth"]["pushes"][DURATIONS.index(bends)] for bends in DRAWN_DURATIONS]


def draw_spins(body, result, bend):
    figure, all_axes = output.pyplot.subplots(1, len(DRAWN_DURATIONS), figsize=(10.0, 4.5), dpi=output.FIGURE_DPI,
                                              sharey=True, layout="constrained")
    for axes, bends, run in zip(all_axes, DRAWN_DURATIONS, drawn_pushes(result)):
        predicted = run["omega_newton"] + gap_from_modes(body, result["far"], "smooth", run["duration"],
                                                         settling.C_SETTLE, run["times"])
        axes.grid(True, color=output.GRID, linewidth=0.8)
        axes.spines[["top", "right"]].set_visible(False)
        axes.axvspan(0.0, run["duration"] / bend, color=output.GRID, alpha=0.5, linewidth=0.0,
                     label="while it is pushed")
        axes.plot(run["times"] / bend, run["omega_far"], color=output.SERIES[0], linewidth=4.0, alpha=0.6,
                  label="the far end (simulated)")
        axes.plot(run["times"] / bend, predicted, color=output.TEXT, linestyle=":", linewidth=1.4,
                  label="the far end (predicted from the modes)")
        axes.plot(run["times"] / bend, run["omega_newton"], color=output.SERIES[1], label="what τ = Iα gives",
                  **output.PREDICTED_STYLE)
        axes.set_xlim(0.0, run["times"][-1] / bend)
        # Two significant digits, written out: 120 %, not 1.2e+02 %.
        error = float(f"{100.0 * largest_gap(run):.2g}")
        axes.set_title(f"a push of {bends:g} bend{'' if bends == 1.0 else 's'}: up to {error:g} % off", loc="left",
                       color=output.TEXT, fontsize=10)
        axes.set_xlabel("time (bends)", color=output.TEXT)
    all_axes[0].set_ylabel("spin ω (1 is the final J·d / I)", color=output.TEXT)
    all_axes[-1].legend(facecolor="white", framealpha=1.0, edgecolor=output.GRID, fontsize=8, loc="upper left")
    figure.suptitle("The slower the push, the closer the far end follows τ = Iα", x=0.01, ha="left", color=output.TEXT)
    output.add_settings_note(figure, f"{settings_note(bend)} Smooth pushes.")
    return output.save_figure(figure, SIMULATION, "torque_spins", for_readme=True)


def write_csvs(result, bend):
    folder = output.run_folder(SIMULATION)
    output.write_csv(folder / "error.csv", [
        ("duration", "bends", DURATIONS), ("bend", "sqrt(m/k)", [bend] * len(DURATIONS))] + [
        (f"{shape}_{kind}", "of J d / I", result[shape][kind])
        for shape in SHAPES for kind in ("simulated", "predicted")])
    output.write_csv(folder / "error_from_modes.csv", [("duration", "bends", LINE_DURATIONS)] + [
        (shape, "of J d / I", result[shape]["line"]) for shape in SHAPES])
    for bends, run in zip(DRAWN_DURATIONS, drawn_pushes(result)):
        output.write_csv(folder / f"spins_smooth_{bends:g}.csv", [
            ("t", "sqrt(m/k)", run["times"]), ("omega_far", "of J d / I", run["omega_far"]),
            ("omega_newton", "of J d / I", run["omega_newton"])])


# Plain ASCII: the Windows console can't print Greek letters.
def report(result, bend):
    print(f"1 bend = {bend:.2f}")
    for shape in SHAPES:
        for bends, simulated, predicted in zip(DURATIONS, result[shape]["simulated"], result[shape]["predicted"]):
            print(f"{shape} push of {bends:g} bends: error {100 * simulated:.4f} %, predicted {100 * predicted:.4f} %")
        simulated, predicted, limit = slopes(result, shape)
        print(f"  slope from {SLOPE_FROM:g} to {DURATIONS[-1]:g} bends: {simulated:.3f}, modes {predicted:.3f}; "
              f"the modes from {DURATIONS[-1]:g} to {LINE_DURATIONS[-1]:g}: {limit:.3f}")


# Two rods, the same total push: all at once, and smoothly over a few bends. Simulation 2's weak dashpots, so the
# bending shows.
def animate(body, far, bend):
    rest, masses, bonds = body
    duration = round(ANIMATED_DURATION * bend / rod.DT) * rod.DT
    final = stiffness.rigid_omega(body, rod.J_SMALL * rod.DIRECTION)
    kicked = integrator.impulse(np.zeros_like(rest), masses, rod.PUSHED, rod.J_SMALL * rod.DIRECTION)
    corner = rest[[rod.PUSHED]]
    drawn = []
    for title, start, force, arrows_until, text in (
            ("Pushed all at once: it whips about as it turns.", kicked, None, panels.PUSH_SHOWN_UNTIL,
             "the push, at t = 0"),
            (f"The same push, smoothly until t = {duration:.0f}: almost a solid stick.",
             np.zeros_like(rest), corner_force(body, rod.J_SMALL, "smooth", duration), duration,
             "being pushed (the arrow isn't to scale)")):
        motion = runs.run_frames(rest, start, masses, bonds, rod.K, rod.C_WAVE, rod.DT, ANIMATE_UNTIL, FRAME_EVERY,
                                 title.split(":")[0], outside_force=force)
        far_spins = measure.omegas(motion["frames"], motion["velocities"], masses, far) / final
        newton = measure.omegas(motion["frames"], motion["velocities"], masses, slice(None)) / final
        drawn.append((title, {
            "frames": np.array([output.magnified_positions(rest, positions, masses, rod.MAGNIFY)
                                for positions in motion["frames"]]),
            "strains": motion["strains"], "times": motion["times"],
            "pushed": ([rod.PUSHED], arrows_until),
            # Adding 0.0 turns a rounded −0.0 into 0.0.
            "readouts": [f"spin, 1 is the final one:  far end {round(spin, 2) + 0.0:.2f},  τ = Iα says {rigid:.2f}"
                         for spin, rigid in zip(far_spins, newton)],
            "arrows": (corner, ARROW_LENGTH, text)}))
    limit = np.quantile(np.abs(drawn[0][1]["strains"]), rod.STRAIN_QUANTILE)
    note = (f"The same total push on each: J = {rod.J_SMALL} straight up on the lower left corner. Motion drawn "
            f"{rod.MAGNIFY:.0f}× larger; numbers and colours are the true ones.\nDashpots c = {rod.C_WAVE}. Time in "
            f"units of √(m/k).")
    return panels.animate_panels(drawn, bonds, drawn[0][1]["times"], limit, SIMULATION, "two_pushes",
                                 "One push, fast and slow.", note, STILLS, FPS, height=6.5, side_by_side=True)


def main():
    body = lattice.triangular_rod(rod.N_ALONG, rod.N_ACROSS)
    bend = modes.slowest_wobble_period(*body, rod.K)
    result = run_pushes(body, bend)
    write_csvs(result, bend)
    report(result, bend)
    print(f"wrote {draw_error(result, bend)}")
    print(f"wrote {draw_spins(body, result, bend)}")
    print(f"wrote {animate(body, result['far'], bend)}")
    output.copy_to_readme(output.run_folder(SIMULATION) / f"two_pushes_t{README_STILL:03.0f}.png",
                          output.README_FIGURES)


if __name__ == "__main__":
    main()
