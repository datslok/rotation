"""Bodies drawn together in one animation: a panel each, stacked, their bonds coloured, on one clock. Shared by the
simulations that compare (docs/architecture/core.md).
"""

import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

from rotation import output
from rotation.progress import report_progress, start_progress

# The push lasts an instant; its arrows stay up this long, a second of video, so they can be seen.
PUSH_SHOWN_UNTIL = 30.0


def bond_segments(positions, bonds):
    return np.stack([positions[bonds[:, 0]], positions[bonds[:, 1]]], axis=1)


# Fixed axes that hold the rod in every frame, with room around it.
def axes_limits(drawn_frames):
    low = drawn_frames.reshape(-1, 2).min(axis=0) - 2.0
    high = drawn_frames.reshape(-1, 2).max(axis=0) + 2.0
    return low, high


# Arrows pointing up, each ending at the particle it pushes, with a line of text saying what they are.
def draw_push(axes, arrows):
    tips, length, text = arrows
    quiver = axes.quiver(tips[:, 0], tips[:, 1], np.zeros(len(tips)), np.full(len(tips), length), pivot="tip",
                         angles="xy", scale_units="xy", scale=1.0, width=0.002, color=output.TEXT, zorder=3)
    label = axes.text(0.01, 0.97, text, transform=axes.transAxes, ha="left", va="top", color=output.TEXT, fontsize=9)
    return quiver, label


# A dotted line across the panel where a signal should have got to, with its label.
def draw_front(axes, top, text):
    line = axes.axvline(0.0, color=output.TEXT_SECONDARY, linestyle=":", linewidth=1.2)
    label = axes.text(0.0, top - 0.5, f" {text}", color=output.TEXT_SECONDARY, fontsize=8, ha="left", va="top")
    return line, label


def move_front(front, x):
    line, label = front
    for artist in front:
        artist.set_visible(bool(np.isfinite(x)))
    if np.isfinite(x):
        line.set_xdata([x, x])
        label.set_x(x)


def colour_bonds(lines, panel, frame):
    if "colours" in panel:
        lines.set_color(panel["colours"][frame])
    else:
        lines.set_array(panel["strains"][frame])


def draw_legend(axes, entries):
    handles = [Line2D([], [], color=colour, linewidth=4.0, label=text) for colour, text in entries]
    axes.legend(handles=handles, loc="lower left", ncols=len(handles), frameon=False, fontsize=9,
                labelcolor=output.TEXT)


# One panel per body, stacked, on the same clock, axes and colour scale. Each panel is (title, dict): its frames and
# strains, a readout text per frame, and, if it has them, the push's arrows, a front (its x in each frame, NaN once it
# has left, and its label), or a colour scale of its own (limit, label). A panel with "colours" (one per frame and
# bond) and a "legend" (colour, text) uses those in place of its strains. Returns the animation's path.
def animate_panels(panels, bonds, times, limit, simulation, name, heading, note, stills, fps, height):
    every_frame = np.concatenate([panel["frames"] for _, panel in panels])
    low, high = axes_limits(every_frame)

    figure, all_axes = output.pyplot.subplots(len(panels), 1, figsize=(10.0, height), dpi=output.FIGURE_DPI,
                                              layout="constrained")
    drawn = []
    for axes, (title, panel) in zip(np.atleast_1d(all_axes), panels):
        axes.set_aspect("equal")
        axes.set_xlim(low[0], high[0])
        axes.set_ylim(low[1], high[1])
        axes.set_axis_off()
        axes.set_title(title, color=output.TEXT, loc="left", fontsize=10)
        lines = LineCollection(bond_segments(panel["frames"][0], bonds), cmap=output.strain_colormap(),
                               linewidths=2.0)
        own_limit, own_label = panel.get("scale", (limit, None))
        if "colours" in panel:
            draw_legend(axes, panel["legend"])
        else:
            lines.set_clim(-own_limit, own_limit)
        colour_bonds(lines, panel, 0)
        axes.add_collection(lines)
        readout = axes.text(0.99, 0.04, "", transform=axes.transAxes, ha="right", va="bottom", color=output.TEXT,
                            fontsize=9)
        push = draw_push(axes, panel["arrows"]) if "arrows" in panel else ()
        front = draw_front(axes, high[1], panel["front"][1]) if "front" in panel else None
        drawn.append((panel, lines, readout, push, front))
        if own_label:
            figure.colorbar(lines, ax=axes, shrink=0.8, pad=0.01).set_label(own_label, color=output.TEXT)
    if limit is not None:
        bar = figure.colorbar(drawn[0][1], ax=all_axes, shrink=0.5, pad=0.01)
        bar.set_label("bond strain: squeezed − / stretched +", color=output.TEXT)
    clock = figure.suptitle("", color=output.TEXT, x=0.01, ha="left")
    output.add_settings_note(figure, note)

    def draw(frame):
        for panel, lines, readout, push, front in drawn:
            lines.set_segments(bond_segments(panel["frames"][frame], bonds))
            colour_bonds(lines, panel, frame)
            readout.set_text(panel["readouts"][frame])
            for artist in push:
                artist.set_visible(times[frame] <= PUSH_SHOWN_UNTIL)
            if front:
                move_front(front, panel["front"][0][frame])
        clock.set_text(f"{heading}   t = {times[frame]:.0f}")

    for t in stills:
        draw(int(np.argmin(np.abs(times - t))))
        figure.savefig(output.run_folder(simulation) / f"{name}_t{t:03.0f}.png")
    movie = output.animation.FuncAnimation(figure, draw, frames=len(times), blit=False)
    progress = start_progress(len(times))
    return output.save_animation(movie, figure, simulation, name, fps,
                                 progress_callback=lambda i, n: report_progress(progress, i + 1, "drawing"))
