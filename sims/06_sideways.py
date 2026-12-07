"""Simulation 6's sideways dampers: simulation 2's rod and small push, with one thing added, an invented damper on every
bond that brakes sideways motion between its two particles (docs/SHOWING.md, "sideways";
docs/simulations/WRONG_FORCE.md).

What it shows: it is the direction of the forces inside a body that lets it turn, not their speed. Nothing here is
instant: the dampers sit between neighbours, as the dashpots do, and their two forces are equal and opposite, so
momentum is kept. But they point across the bond, not along it, and the rod's turning dies with nobody touching it.

The invented law lives here only, never in the shared package (.claude/rules/physics.md).

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/06_sideways.py
Writes out/06_sideways/: the figure, its CSV, the animation and a few of its frames as PNGs. The figure and one frame
also go to docs/figures/ for the README and the simulation's page.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, output, panels, runs  # noqa: E402
from rotation.progress import report_progress, start_progress  # noqa: E402
from rotation.vectors import sideways  # noqa: E402

SIMULATION = "06_sideways"

rod = runs.load_simulation("02_rod.py")

# Weak enough that the rod is seen to start turning, about 9 degrees as drawn, before it gives up.
C_SIDEWAYS = 0.2
# About four of the braking's time constants, so 1 or 2 % of the turning is left.
UNTIL = 1100.0
FRAME_EVERY = 4.0
FPS = 15
STILLS = (0.0, 100.0, 480.0, 1100.0)
README_STILL = 1100.0
ARROW_LENGTH = 4.0


# The invented law: a dashpot's kick, but across each bond. Seen from particles turned a quarter turn about the origin,
# "across" is "along", so the real dashpot's own function does it, handed the turned positions.
def sideways_kick(positions, velocities, masses, groups, strength, tau):
    turned = sideways(positions)
    for group in groups:
        velocities = forces.dashpot_kick(turned, velocities, masses, group, strength, tau)
    return velocities


# How fast a body turning as one loses its spin. At spin ω, the ends of a bond of length ℓ pass each other sideways at
# ω ℓ, so its damper pulls them with c ω ℓ, a torque of −c ω ℓ². Summed over the bonds, dω/dt = −(c Σ ℓ² / I) ω.
def braking_rate(body, strength):
    rest, masses, bonds = body
    return strength * np.sum(forces.bond_lengths(rest, bonds) ** 2) / measure.moment_of_inertia(rest, masses)


# As runs.run_frames, with half a sideways kick before and after each step, the second in reverse order.
def run_sideways(body, J, strength, until, every):
    positions, masses, bonds = body
    velocities = integrator.impulse(np.zeros_like(positions), masses, rod.PUSHED, J)
    rest = forces.rest_lengths(positions, bonds)
    groups = integrator.dashpot_groups(bonds)
    spring = forces.spring_forces(positions, bonds, rest, rod.K)
    no_force = np.zeros_like(positions)
    n_frames = round(until / every) + 1
    run = {"times": np.arange(n_frames) * every, "frames": np.zeros((n_frames, len(positions), 2)),
           "velocities": np.zeros((n_frames, len(positions), 2)), "strains": np.zeros((n_frames, len(bonds))),
           "L": np.zeros(n_frames)}
    progress = start_progress(n_frames - 1)
    for frame in range(n_frames):
        run["frames"][frame] = positions
        run["velocities"][frame] = velocities
        run["strains"][frame] = forces.bond_strain(positions, bonds, rest)
        run["L"][frame] = measure.angular_momentum(positions, velocities, masses)
        report_progress(progress, frame, "sideways dampers")
        if frame == n_frames - 1:
            break
        for _ in range(round(every / rod.DT)):
            velocities = sideways_kick(positions, velocities, masses, groups, strength, rod.DT / 2)
            positions, velocities, spring = integrator.step(positions, velocities, spring, masses, bonds, rest, rod.K,
                                                            rod.C_WAVE, rod.DT, groups, no_force, no_force)
            velocities = sideways_kick(positions, velocities, masses, groups[::-1], strength, rod.DT / 2)
    return run


def run_both():
    body = lattice.triangular_rod(rod.N_ALONG, rod.N_ACROSS)
    real = rod.run_wave(rod.J_SMALL, rod.C_WAVE, UNTIL, FRAME_EVERY, "the real rod")
    braked = run_sideways(body, rod.J_SMALL * rod.DIRECTION, C_SIDEWAYS, UNTIL, FRAME_EVERY)
    for run in (real, braked):
        run["L_share"] = run["L"] / run["L"][0]
        run["slide"] = np.array([measure.momentum(v, body[1])[1] for v in run["velocities"]]) / rod.J_SMALL
        run["angle"] = np.array([measure.best_fit_turn(body[0], positions, body[1])[1] for positions in run["frames"]])
    return {"body": body, "real": real, "braked": braked, "rate": braking_rate(body, C_SIDEWAYS),
            "estimate": np.exp(-braking_rate(body, C_SIDEWAYS) * real["times"])}


def draw_L(result):
    figure, axes = output.new_figure()
    times = result["real"]["times"]
    for share, colour, label in (
            (result["real"]["L_share"], output.SERIES[0], "real forces, along the bonds (simulated)"),
            (result["braked"]["L_share"], output.SERIES[1], "with invented sideways dampers (simulated)")):
        axes.plot(times, 100.0 * share, color=colour, linewidth=4.0, alpha=0.6, label=label)
    axes.axhline(100.0, color=output.TEXT, label="predicted: J·d, kept", **output.PREDICTED_STYLE)
    axes.plot(times, 100.0 * result["estimate"], color=output.TEXT, linestyle=":", linewidth=1.6,
              label="estimated: a rod turning as one, braked by every bond")
    axes.axhline(0.0, color=output.SERIES[2], linewidth=1.6, label="the invented even split: 0 at once (its formula)")
    axes.set_xlim(0.0, times[-1])
    axes.set_ylim(-5.0, 110.0)
    axes.set_xlabel("time since the push, √(m/k)", color=output.TEXT)
    axes.set_ylabel("angular momentum\n(% of the push's J·d)", color=output.TEXT)
    axes.set_title("Let forces point sideways, and the turning dies by itself", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="center right", bbox_to_anchor=(1.0, 0.62))
    output.add_settings_note(figure, f"J = {rod.J_SMALL} straight up on the lower left corner; dashpots c = "
                                     f"{rod.C_WAVE}, sideways dampers {C_SIDEWAYS}. Nothing touches the rods "
                                     f"after the push.")
    return output.save_figure(figure, SIMULATION, "sideways_L", for_readme=True)


def animate(result):
    rest, masses, bonds = result["body"]
    drawn = []
    for title, run in (("Real forces, along the bonds: it bends, turns, and keeps turning.", result["real"]),
                       ("With invented sideways dampers: it starts to turn, then gives up.", result["braked"])):
        drawn.append((title, {
            "frames": np.array([output.magnified_positions(rest, positions, masses, rod.MAGNIFY)
                                for positions in run["frames"]]),
            "strains": run["strains"],
            "readouts": [f"of the push's:  momentum {100 * slide:.0f} %,  angular momentum {100 * share:.0f} %"
                         for slide, share in zip(run["slide"], run["L_share"])],
            "arrows": (rest[[rod.PUSHED]], ARROW_LENGTH, "the push, at t = 0")}))
    limit = np.quantile(np.abs(result["real"]["strains"]), rod.STRAIN_QUANTILE)
    note = (f"The same push on each: J = {rod.J_SMALL} straight up on the lower left corner. Motion drawn "
            f"{rod.MAGNIFY:.0f}× larger; numbers and colours are the true ones.\nDashpots c = {rod.C_WAVE}, sideways "
            f"dampers {C_SIDEWAYS}. Time in units of √(m/k).")
    return panels.animate_panels(drawn, bonds, result["real"]["times"], limit, SIMULATION, "giving_up",
                                 "Only the direction is different.", note, STILLS, FPS, height=6.5, side_by_side=True)


def write_numbers(result):
    real, braked = result["real"], result["braked"]
    output.write_csv(output.run_folder(SIMULATION) / "sideways.csv", [
        ("t", "sqrt(m/k)", real["times"]), ("L_real", "of J d", real["L_share"]),
        ("L_sideways", "of J d", braked["L_share"]), ("L_estimated", "of J d", result["estimate"]),
        ("P_real", "of J", real["slide"]), ("P_sideways", "of J", braked["slide"]),
        ("angle_real", "rad", real["angle"]), ("angle_sideways", "rad", braked["angle"])])


# Plain ASCII: the Windows console can't print Greek letters.
def report(result):
    real, braked = result["real"], result["braked"]
    print(f"braking time constant, a rod turning as one: {1.0 / result['rate']:.1f}")
    for name, run in (("real", real), ("sideways", braked)):
        print(f"{name}: L off J d by at most {np.max(np.abs(run['L_share'] - 1.0)):.1e}; P off J by at most "
              f"{np.max(np.abs(run['slide'] - 1.0)):.1e}; turned {rod.MAGNIFY * np.degrees(run['angle'][-1]):.1f} "
              f"degrees as drawn")
    for t in (20.0, 100.0, 200.0, 500.0, 800.0, 1100.0):
        n = int(np.argmin(np.abs(real["times"] - t)))
        print(f"  t = {t:g}: L {100 * braked['L_share'][n]:.2f} %, estimated {100 * result['estimate'][n]:.2f} %")
    gap = braked["L_share"] - result["estimate"]
    n = int(np.argmax(np.abs(gap)))
    print(f"  furthest from the estimate: {100 * gap[n]:+.2f} points of J d, at t = {real['times'][n]:g}")


def main():
    result = run_both()
    write_numbers(result)
    report(result)
    print(f"wrote {draw_L(result)}")
    print(f"wrote {animate(result)}")
    output.copy_to_readme(output.run_folder(SIMULATION) / f"giving_up_t{README_STILL:03.0f}.png", output.README_FIGURES)


if __name__ == "__main__":
    main()
