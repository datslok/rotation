"""Simulation 6, the wrong force law, first as "three universes": the rod of simulation 2 and its hard push, under
three sets of laws, side by side in one animation (docs/SHOWING.md, "three universes").

- Ours: central springs, sound slower than light. The rod bends, then turns.
- Newton's ideal rigid body, an idealisation: infinitely stiff, no speed limit. It turns at once, at J·d / I.
- Rigid and causal, an invented law: the push is shared evenly over the body at once, so it slides as a block and
  never turns. It keeps momentum, and the angular momentum the push put in vanishes.

Our universe keeps angular momentum, so it has no rigid bodies; the invented one keeps rigid bodies, so it loses
angular momentum. The invented law lives here only, never in the shared package (.claude/rules/physics.md).

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/06_wrong_force.py
Writes out/06_wrong_force/: the animation, and a few of its frames as PNGs to look at.
"""

import sys
from pathlib import Path

import numpy as np
from matplotlib.collections import LineCollection

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import measure, output, predict, runs  # noqa: E402
from rotation.progress import report_progress, start_progress  # noqa: E402

SIMULATION = "06_wrong_force"

# The same rod, push, damping and clock as simulation 2's true-scale animation, so the first panel is that run.
rod = runs.load_simulation("02_rod.py")
J = rod.J_HARD * rod.DIRECTION
STILLS = (0.0, 40.0, 150.0, 320.0)


# The invented law: when one particle is pushed, every particle at once gets an equal share of the push per unit mass,
# Δv = J / M. Momentum comes out right; the turn the push should give is lost.
def share_the_push(velocities, masses, J):
    return velocities + J / np.sum(masses)


def universes():
    wave = rod.run_wave(rod.J_HARD, rod.C_WAVE, rod.ANIMATE_UNTIL, rod.FRAME_EVERY, "our universe")
    rest, masses, bonds = wave["rest"], wave["masses"], wave["bonds"]
    times = wave["times"]
    J_d = predict.omega_from_impulse(rest[rod.PUSHED] - measure.centre_of_mass(rest, masses), J, 1.0)

    newton = {"frames": np.array([predict.rigid_body_after_impulse(rest, masses, rod.PUSHED, J, t) for t in times]),
              "strains": np.zeros_like(wave["strains"]), "L": np.full(len(times), J_d)}
    shared = runs.run_frames(rest, share_the_push(np.zeros_like(rest), masses, J), masses, bonds, rod.K,
                             rod.C_WAVE, rod.DT, rod.ANIMATE_UNTIL, rod.FRAME_EVERY, "invented universe")
    titles = [
        "Our universe: central springs, sound slower than light. It bends, then turns.",
        "Newton's ideal rigid body (an idealisation: infinitely stiff, no speed limit). It turns at once.",
        "Invented law, rigid and causal: the push shared evenly at once. It slides and never turns.",
    ]
    return {"times": times, "bonds": bonds, "J_d": J_d, "panels": list(zip(titles, [wave, newton, shared]))}


def animate(world):
    bonds, times, J_d = world["bonds"], world["times"], world["J_d"]
    panels = world["panels"]
    every_frame = np.concatenate([panel["frames"] for _, panel in panels])
    low, high = rod.axes_limits(every_frame)
    limit = np.quantile(np.abs(panels[0][1]["strains"]), rod.STRAIN_QUANTILE)

    figure, all_axes = output.pyplot.subplots(3, 1, figsize=(10.0, 9.0), dpi=output.FIGURE_DPI, layout="constrained")
    drawn = []
    for axes, (title, panel) in zip(all_axes, panels):
        axes.set_aspect("equal")
        axes.set_xlim(low[0], high[0])
        axes.set_ylim(low[1], high[1])
        axes.set_axis_off()
        axes.set_title(title, color=output.TEXT, loc="left", fontsize=10)
        lines = LineCollection(rod.bond_segments(panel["frames"][0], bonds), cmap=output.strain_colormap(),
                               linewidths=2.0)
        lines.set_clim(-limit, limit)
        lines.set_array(panel["strains"][0])
        axes.add_collection(lines)
        readout = axes.text(0.99, 0.04, "", transform=axes.transAxes, ha="right", va="bottom", color=output.TEXT,
                            fontsize=9)
        drawn.append((panel, lines, readout))
    bar = figure.colorbar(drawn[0][1], ax=all_axes, shrink=0.5, pad=0.01)
    bar.set_label("bond strain: squeezed − / stretched +", color=output.TEXT)
    clock = figure.suptitle("", color=output.TEXT, x=0.01, ha="left")
    output.add_settings_note(figure, f"The same push on each: J = {rod.J_HARD} straight up on the lower left corner, "
                                     f"at true scale; c = {rod.C_WAVE}. Time in units of √(m/k).")

    def draw(frame):
        for panel, lines, readout in drawn:
            lines.set_segments(rod.bond_segments(panel["frames"][frame], bonds))
            lines.set_array(panel["strains"][frame])
            readout.set_text(f"angular momentum L = {panel['L'][frame]:+.3f}   (the push put in J·d = {J_d:+.3f})")
        clock.set_text(f"Three universes, one push.   t = {times[frame]:.0f}")
        return [item for _, lines, readout in drawn for item in (lines, readout)] + [clock]

    for t in STILLS:
        draw(int(round(t / rod.FRAME_EVERY)))
        figure.savefig(output.run_folder(SIMULATION) / f"three_universes_t{t:03.0f}.png")
    movie = output.animation.FuncAnimation(figure, draw, frames=len(times), blit=False)
    progress = start_progress(len(times))
    return output.save_animation(movie, figure, SIMULATION, "three_universes", rod.FPS,
                                 progress_callback=lambda i, n: report_progress(progress, i + 1, "drawing"))


def main():
    print(f"wrote {animate(universes())}")


if __name__ == "__main__":
    main()
