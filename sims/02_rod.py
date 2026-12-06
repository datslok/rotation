"""Simulation 2, the rod: a 40 × 6 triangular lattice pushed sideways on one corner (docs/THEORY.md, simulation 2;
README.md).

What it shows, so far: two animations of the bonds' strain after the push. The deformation wave crosses the rod,
the far end whips, and the body starts to turn. One animation is the small push the measurements use, its motion
drawn magnified; the other is a push 100 times harder at true scale, which a linear body would draw exactly like the
first, so where they differ is the nonlinearity (docs/THEORY.md, "Simulation 2 is animated twice").

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/02_rod.py
Writes out/02_rod/: the two animations, and a few of their frames as PNGs to look at.
"""

import sys
from pathlib import Path

import numpy as np
from matplotlib.collections import LineCollection

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, output  # noqa: E402
from rotation.progress import report_progress, start_progress  # noqa: E402

SIMULATION = "02_rod"

# The body, in the units of docs/THEORY.md: unit masses, spacing 1, k = 1, so one unit of time is √(m/k).
N_ALONG = 40
N_ACROSS = 6
K = 1.0
# Weak damping, so the front stays sharp, where the wave is the point (docs/THEORY.md, "The damping strength").
C_WAVE = 0.5
DT = 0.05
# The push: straight up on the first corner, particle 0, at t = 0.
PUSHED = 0
DIRECTION = np.array([0.0, 1.0])
# The small push the measurements use, and the hard one shown at true scale. Its motion is drawn magnified by their
# ratio, so a linear body would look the same in both animations.
J_SMALL = 0.01
J_HARD = 1.0
MAGNIFY = J_HARD / J_SMALL
# The first signal's speed, √(9/8) a√(k/m) (docs/research/LATTICE.md), drawn as a moving mark along the rod.
V_L = np.sqrt(9.0 / 8.0)

# About one period of the slowest bending wobble (321): the wave's crossings, the whip, the start of the turn.
ANIMATE_UNTIL = 330.0
FRAME_EVERY = 1.0
FPS = 30
# Frames also saved as PNGs, to check the animation without playing it.
STILLS = (0.0, 20.0, 40.0, 70.0, 150.0, 320.0)
# The colour scale ends at this quantile of the bonds' strain over the whole animation, so the corner's first jolt
# doesn't wash out the wave; stronger strain shows in the end colour.
STRAIN_QUANTILE = 0.995


# Steps the rod from the push until `until`, keeping the positions and the bonds' strain every `every` time units.
def run_wave(J, c, until, every, progress_label):
    positions, masses, bonds = lattice.triangular_rod(N_ALONG, N_ACROSS)
    rest_positions = positions.copy()
    rest = forces.rest_lengths(positions, bonds)
    velocities = integrator.impulse(np.zeros_like(positions), masses, PUSHED, J * DIRECTION)
    groups = integrator.dashpot_groups(bonds)
    spring = forces.spring_forces(positions, bonds, rest, K)
    no_force = np.zeros_like(positions)
    steps_per_frame = round(every / DT)
    n_frames = round(until / every) + 1
    times = np.arange(n_frames) * every
    frames = np.zeros((n_frames, len(positions), 2))
    strains = np.zeros((n_frames, len(bonds)))
    progress = start_progress(n_frames - 1)
    for frame in range(n_frames):
        frames[frame] = positions
        strains[frame] = forces.bond_strain(positions, bonds, rest)
        report_progress(progress, frame, progress_label)
        if frame == n_frames - 1:
            break
        for _ in range(steps_per_frame):
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, masses, bonds, rest, K, c, DT, groups, no_force, no_force)
    return {"times": times, "frames": frames, "strains": strains, "rest": rest_positions, "masses": masses,
            "bonds": bonds}


def bond_segments(positions, bonds):
    return np.stack([positions[bonds[:, 0]], positions[bonds[:, 1]]], axis=1)


# Fixed axes that hold the rod in every frame, with room around it.
def axes_limits(drawn_frames):
    low = drawn_frames.reshape(-1, 2).min(axis=0) - 2.0
    high = drawn_frames.reshape(-1, 2).max(axis=0) + 2.0
    return low, high


def animate(wave, factor, name, caption, progress_label):
    drawn = np.array([output.magnified_positions(wave["rest"], positions, wave["masses"], factor)
                      for positions in wave["frames"]])
    limit = np.quantile(np.abs(wave["strains"]), STRAIN_QUANTILE)
    low, high = axes_limits(drawn)

    figure, axes = output.pyplot.subplots(figsize=(10.0, 4.2), dpi=output.FIGURE_DPI, layout="constrained")
    axes.set_aspect("equal")
    axes.set_xlim(low[0], high[0])
    axes.set_ylim(low[1], high[1])
    axes.set_axis_off()
    lines = LineCollection(bond_segments(drawn[0], wave["bonds"]), cmap=output.strain_colormap(), linewidths=2.0)
    lines.set_clim(-limit, limit)
    lines.set_array(wave["strains"][0])
    axes.add_collection(lines)
    bar = figure.colorbar(lines, ax=axes, shrink=0.8, pad=0.01)
    bar.set_label("bond strain: squeezed − / stretched +", color=output.TEXT)
    front = axes.axvline(0.0, color=output.TEXT_SECONDARY, linestyle=":", linewidth=1.2)
    front_label = axes.text(0.0, high[1] - 0.5, "first signal, v_L·t", color=output.TEXT_SECONDARY, fontsize=8,
                            ha="left", va="top")
    clock = axes.set_title("", color=output.TEXT, loc="left")
    output.add_settings_note(figure, caption)
    left = wave["rest"][:, 0].min()

    def draw(frame):
        lines.set_segments(bond_segments(drawn[frame], wave["bonds"]))
        lines.set_array(wave["strains"][frame])
        x = left + V_L * wave["times"][frame]
        front.set_xdata([x, x])
        front.set_visible(x <= wave["rest"][:, 0].max())
        front_label.set_x(x)
        front_label.set_visible(front.get_visible())
        clock.set_text(f"t = {wave['times'][frame]:.0f}  (one unit √(m/k); slowest bending period 321)")
        return lines, front, front_label, clock

    for t in STILLS:
        draw(int(round(t / FRAME_EVERY)))
        figure.savefig(output.run_folder(SIMULATION) / f"{name}_t{t:03.0f}.png")
    movie = output.animation.FuncAnimation(figure, draw, frames=len(drawn), blit=False)
    progress = start_progress(len(drawn))
    return output.save_animation(movie, figure, SIMULATION, name, FPS,
                                 progress_callback=lambda i, n: report_progress(progress, i + 1, progress_label))


def main():
    small = run_wave(J_SMALL, C_WAVE, ANIMATE_UNTIL, FRAME_EVERY, "small push")
    path = animate(small, MAGNIFY, "rod_wave_magnified",
                   f"J = {J_SMALL} on the lower left corner, c = {C_WAVE}: the run the figures measure. Colour: the "
                   f"true strain.\nMotion drawn {MAGNIFY:.0f}× larger: slide and turn as a slide and turn, "
                   f"deformation in the rod's frame.", "drawing the small push")
    print(f"wrote {path}")
    hard = run_wave(J_HARD, C_WAVE, ANIMATE_UNTIL, FRAME_EVERY, "hard push")
    path = animate(hard, 1.0, "rod_wave_true_scale",
                   f"J = {J_HARD} on the lower left corner, c = {C_WAVE}, at true scale: not the run the figures "
                   f"measure.\nThe corner leaves at about the sound speed, so the body is nonlinear near it; a "
                   f"linear one would look like the small push drawn {MAGNIFY:.0f}× larger.", "drawing the hard push")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
