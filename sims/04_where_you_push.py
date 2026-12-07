"""Simulation 4, where you push: simulation 2's rod and push, at different places along the rod (docs/SHOWING.md,
"Simulation 4"; docs/simulations/WHERE_YOU_PUSH.md).

What it shows: the final spin grows in step with the lever arm d, as J·d / I, and is zero for a push through the
centre, while the rod slides as fast wherever it is pushed. Angular momentum fixes the line; what the runs test is that
the rod's two ends really end up turning together, wherever the push lands.

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/04_where_you_push.py
Writes out/04_where_you_push/: the figure and its CSV, the animation and a few of its frames as PNGs. The figure and one
frame also go to docs/figures/ for the README.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import integrator, lattice, measure, modes, output, panels, runs  # noqa: E402

SIMULATION = "04_where_you_push"

rod = runs.load_simulation("02_rod.py")
settling = runs.load_simulation("02_rod_settling.py")
universes = runs.load_simulation("06_wrong_force.py")

# The bottom row's columns pushed one at a time, left and right of the centre; the push through it is added to them.
COLUMNS = (0, 7, 14, 28, 39)
# The animation's two pushes off the centre: at the end, and half as far out (9.75 of 19.75).
END_COLUMN = 0
HALFWAY_COLUMN = 10

FRAME_EVERY = 2.0
FPS = 15
STILLS = (0.0, 40.0, 150.0, 320.0)
# Bending and turning both show.
README_STILL = 150.0
# The whole push's arrow; a shared push's arrows are its shares of this.
ARROW_LENGTH = 4.0


# A push straight up, as (particle, share of J) pairs. No particle sits under the centre of mass, as odd rows are
# shifted, so a push through the centre is shared by the bottom row's two nearest, the nearer taking more: their
# turning effects cancel (the user's choice).
def centre_push(body, n_along):
    rest, masses, _ = body
    x = measure.centre_of_mass(rest, masses)[0]
    left = int(np.searchsorted(rest[:n_along, 0], x)) - 1
    right_share = float((x - rest[left, 0]) / (rest[left + 1, 0] - rest[left, 0]))
    return (left, 1.0 - right_share), (left + 1, right_share)


# How far right of the centre of mass the push lands, its parts weighted by their shares.
def lever_arm(body, push):
    rest, masses, _ = body
    return float(sum(share * rest[particle, 0] for particle, share in push) - measure.centre_of_mass(rest, masses)[0])


def pushed_velocities(body, push, J):
    rest, masses, _ = body
    velocities = np.zeros_like(rest)
    for particle, share in push:
        velocities = integrator.impulse(velocities, masses, particle, share * J * rod.DIRECTION)
    return velocities


# The first and the last n_columns columns: each end's spin is read on its own.
def end_patches(n_along, n_across, n_columns):
    last = lattice.last_columns(n_along, n_across, n_columns)
    return last - (n_along - n_columns), last


# Pushes the body and lets it settle: each end's own spin then, and the slide. L's drift is absolute: through the
# centre there is none to compare it with.
def settle(body, push, J, ends, c, until):
    rest, masses, bonds = body
    start = pushed_velocities(body, push, J)
    run = runs.run_frames(rest, start, masses, bonds, rod.K, c, rod.DT, until, settling.SAMPLE_EVERY,
                          f"pushed {lever_arm(body, push):+.2f} from the centre", joint_dashpots=True)
    wobble = np.array([measure.wobble_energy(positions, velocities, masses)
                       for positions, velocities in zip(run["frames"], run["velocities"])])
    wait = modes.slowest_wobble_period(rest, masses, bonds, rod.K) / 2.0
    settled = settling.settled_times(run["times"], wobble, measure.kinetic_energy(start, masses), wait)
    result = {"d": lever_arm(body, push), "L_drift": np.max(np.abs(run["L"] - run["L"][0])), "settled": None}
    if settled is None:
        return result
    frame = int(np.flatnonzero(run["times"] == settled[1])[0])
    positions, velocities = run["frames"][frame], run["velocities"][frame]
    return result | {"settled": settled[1], "V": measure.rigid_fit(positions, velocities, masses)[0],
                     "omega_ends": [measure.rigid_fit(positions[end], velocities[end], masses[end])[1]
                                    for end in ends]}


def run_pushes(body):
    ends = end_patches(rod.N_ALONG, rod.N_ACROSS, settling.FAR_COLUMNS)
    pushes = [((column, 1.0),) for column in COLUMNS] + [centre_push(body, rod.N_ALONG)]
    pushes.sort(key=lambda push: lever_arm(body, push))
    return [settle(body, push, rod.J_SMALL, ends, settling.C_SETTLE, settling.UNTIL) for push in pushes]


# The final spins times I / J: the lever arm each end's spin stands for, d itself if the prediction holds. One row a
# push, the left end's and the right end's.
def arms_from_spins(body, results):
    rest, masses, _ = body
    return np.array([result["omega_ends"] for result in results]) * measure.moment_of_inertia(rest, masses) / rod.J_SMALL


def draw_spins(body, results):
    arms = arms_from_spins(body, results)
    d = np.array([result["d"] for result in results])
    longest = np.max(np.abs(d))
    figure, axes = output.new_figure()
    axes.axhline(0.0, color=output.TEXT_SECONDARY, linewidth=0.8)
    axes.axvline(0.0, color=output.TEXT_SECONDARY, linewidth=0.8)
    axes.plot([-longest, longest], [-1.0, 1.0], color=output.TEXT, label="J·d / I (predicted)", **output.PREDICTED_STYLE)
    axes.plot(d, arms[:, 0] / longest, color=output.SERIES[0], marker="o", markersize=12, markerfacecolor="none",
              markeredgewidth=1.8, linestyle="none", label="the rod's left end (simulated)")
    axes.plot(d, arms[:, 1] / longest, color=output.SERIES[1], marker="o", markersize=5, linestyle="none",
              label="the rod's right end (simulated)")
    axes.annotate("pushed through the centre:\nit slides and doesn't turn", (0.0, 0.0), (3.0, -0.45), fontsize=9,
                  color=output.TEXT, arrowprops={"arrowstyle": "-", "color": output.TEXT_SECONDARY, "shrinkB": 8})
    axes.set_xlabel("where the push lands: d, spacings right of the centre", color=output.TEXT)
    axes.set_ylabel("final spin (1 = pushed at the end)\nclockwise − / counterclockwise +", color=output.TEXT)
    axes.set_title("Twice as far from the centre, twice the spin", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=9, loc="upper left")
    output.add_settings_note(figure, f"The same push each time, J = {rod.J_SMALL} straight up on the bottom edge; strong "
                                     f"dashpots, c = {settling.C_SETTLE:g}. Each end: its "
                                     f"{settling.FAR_COLUMNS} outermost columns.\nNo particle sits under the centre, so "
                                     f"that push is shared: ¼ on the particle to its left, ¾ on the nearer one to its "
                                     f"right.")
    return output.save_figure(figure, SIMULATION, "where_you_push", for_readme=True)


def write_numbers(body, results):
    rest, masses, _ = body
    arms = arms_from_spins(body, results)
    per_arm = rod.J_SMALL / measure.moment_of_inertia(rest, masses)
    d = np.array([result["d"] for result in results])
    output.write_csv(output.run_folder(SIMULATION) / "where_you_push.csv", [
        ("d", "a", d), ("omega_predicted", "sqrt(k/m)", per_arm * d),
        ("omega_left", "sqrt(k/m)", per_arm * arms[:, 0]), ("omega_right", "sqrt(k/m)", per_arm * arms[:, 1]),
        ("V_y", "a sqrt(k/m)", [result["V"][1] for result in results]),
        ("settled", "sqrt(m/k)", [result["settled"] for result in results])])


# Plain ASCII: the Windows console can't print Greek letters.
def report(body, results):
    masses = body[1]
    arms = arms_from_spins(body, results)
    for result, (left, right) in zip(results, arms):
        print(f"pushed at d = {result['d']:+7.2f}: spin times I / J is {left:+.4f} (left end), {right:+.4f} (right end); "
              f"slides at {result['V'][1] * np.sum(masses) / rod.J_SMALL:.12f} J / M; settled at {result['settled']}; "
              f"L drift {result['L_drift'] / rod.J_SMALL:.1e} of J")
    d = np.array([result["d"] for result in results])
    print(f"largest error {np.max(np.abs(arms - d[:, None])):.4f} spacings of lever arm")
    # Each end on its own: what is left of the bend turns them opposite ways, so their mean would hide it.
    for name, spins in zip(("left", "right"), arms.T):
        slope, at_centre = np.polyfit(d, spins, 1)
        print(f"line through the {name} end's spins: slope {slope:.5f} (predicted 1), {at_centre:+.4f} at the centre "
              f"(predicted 0)")


# Three rods pushed in three places, side by side, with simulation 2's weak dashpots, so the bending shows.
def animate(body):
    rest, masses, bonds = body
    pushes = (("Pushed at the end: it bends, then turns.", "the push, at t = 0", ((END_COLUMN, 1.0),)),
              ("Pushed halfway out: about half the angular momentum, about half the turn.", "the push, at t = 0",
               ((HALFWAY_COLUMN, 1.0),)),
              ("Pushed through the centre: it bends and slides, and never turns.",
               "the push, at t = 0: ¼ and ¾ of it, either side of the centre", centre_push(body, rod.N_ALONG)))
    drawn = []
    for title, text, push in pushes:
        motion = runs.run_frames(rest, pushed_velocities(body, push, rod.J_SMALL), masses, bonds, rod.K, rod.C_WAVE,
                                 rod.DT, rod.ANIMATE_UNTIL, FRAME_EVERY, title.split(":")[0])
        frames = np.array([output.magnified_positions(rest, positions, masses, rod.MAGNIFY)
                           for positions in motion["frames"]])
        J_d = rod.J_SMALL * lever_arm(body, push)
        particles, shares = zip(*push)
        drawn.append((title, {"frames": frames, "strains": motion["strains"], "times": motion["times"],
                              "readouts": [universes.L_text(L, J_d, 4) for L in motion["L"]],
                              "arrows": (rest[list(particles)], ARROW_LENGTH * np.array(shares), text)}))
    limit = np.quantile(np.abs(drawn[0][1]["strains"]), rod.STRAIN_QUANTILE)
    note = (f"The same push on each: J = {rod.J_SMALL} straight up on the bottom edge. Motion drawn {rod.MAGNIFY:.0f}× "
            f"larger; numbers and colours are the true ones.\nDashpots c = {rod.C_WAVE}. Time in units of √(m/k).")
    return panels.animate_panels(drawn, bonds, drawn[0][1]["times"], limit, SIMULATION, "three_places",
                                 "One push, three places.", note, STILLS, FPS, height=9.0)


def main():
    body = lattice.triangular_rod(rod.N_ALONG, rod.N_ACROSS)
    results = run_pushes(body)
    write_numbers(body, results)
    report(body, results)
    print(f"wrote {draw_spins(body, results)}")
    print(f"wrote {animate(body)}")
    output.copy_to_readme(output.run_folder(SIMULATION) / f"three_places_t{README_STILL:03.0f}.png",
                          output.README_FIGURES)


if __name__ == "__main__":
    main()
