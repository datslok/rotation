"""What a run leaves behind: CSVs of its numbers, figures and animations, in out/<simulation>/. The figures the README
shows also go to docs/figures/, and every .mp4 to docs/videos/ (docs/SHOWING.md, "Figures" and "Videos").

Matplotlib draws off screen: the Agg backend is set here, before pyplot is imported, so no window ever opens and
blocks a run (CLAUDE.md rule 11). Simulations import pyplot from this module, so the order can't go wrong.
"""

import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import animation, pyplot  # noqa: E402  (after the backend is set)

from rotation import measure  # noqa: E402
from rotation.vectors import rotate  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT = REPO_ROOT / "out"
README_FIGURES = REPO_ROOT / "docs" / "figures"
VIDEOS = REPO_ROOT / "docs" / "videos"

# 17 significant digits always read back as the same float, and C's printf writes the same with %.17g, so a Caracal
# run can be compared with a Python one value by value (rule 10).
NUMBER_FORMAT = ".17g"


# The figures' colours, from a validated colour-blind-safe palette, in its fixed order: a series keeps its slot in
# every figure. Text and axes stay grey, so colour only ever says which series.
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]
TEXT = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e5e5e5"
FIGURE_SIZE = (8.0, 4.5)
FIGURE_DPI = 150
# Measured lines are solid, predicted ones dashed, the same in every figure.
MEASURED_STYLE = {"linestyle": "-", "linewidth": 1.6}
PREDICTED_STYLE = {"linestyle": "--", "linewidth": 1.6}


# Strain is coloured on a diverging scale: squeezed blue, unstrained grey, stretched red (the palette's diverging
# pair), so the eye reads the sign before the size.
STRAIN_SQUEEZED = "#257de0"
STRAIN_NONE = "#efefef"
STRAIN_STRETCHED = "#ec4647"


def strain_colormap():
    return matplotlib.colors.LinearSegmentedColormap.from_list(
        "strain", [STRAIN_SQUEEZED, STRAIN_NONE, STRAIN_STRETCHED])


# A figure with one plot, quiet axes: a light grid behind, no box on the top and right.
def new_figure():
    figure, axes = pyplot.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI, layout="constrained")
    axes.grid(True, color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    for side in ("top", "right"):
        axes.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        axes.spines[side].set_color(TEXT_SECONDARY)
    axes.tick_params(colors=TEXT_SECONDARY, labelcolor=TEXT)
    return figure, axes


# The run's settings in small grey text under the plot, so a figure always says how it was made. As the figure's
# own x label, the layout makes room for it below the axes' label.
def add_settings_note(figure, text):
    figure.supxlabel(text, x=0.01, ha="left", color=TEXT_SECONDARY, fontsize=8)


# Where to draw a body whose motion is too small to see, magnified by a factor (docs/SHOWING.md, simulation 2's
# animations). The best-fit slide is magnified as a slide and the turn as a turn, so the rod doesn't look stretched
# by its own rotation; what is left over, the deformation, is magnified in the body's own frame. A factor of 1
# draws the body where it is.
def magnified_positions(rest, positions, masses, factor):
    shift, angle = measure.best_fit_turn(rest, positions, masses)
    rest_centre = measure.centre_of_mass(rest, masses)
    offsets = rest - rest_centre
    deformation = measure.deformation(rest, positions, masses)
    return rest_centre + factor * shift + rotate(offsets + factor * deformation, factor * angle)


def run_folder(simulation, out_root=OUT):
    folder = Path(out_root) / simulation
    folder.mkdir(parents=True, exist_ok=True)
    return folder


# columns: (name, unit, values) for each column, in order. The header reads "name [unit]", so each number keeps its
# unit. LF line endings on every machine, so the same numbers give the same bytes.
def write_csv(path, columns):
    lengths = {len(values) for _, _, values in columns}
    if len(lengths) != 1:
        raise ValueError(f"columns of different lengths: {sorted(lengths)}")
    header = ",".join(f"{name} [{unit}]" for name, unit, _ in columns)
    rows = zip(*(values for _, _, values in columns))
    lines = [header] + [",".join(format(float(value), NUMBER_FORMAT) for value in row) for row in rows]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def copy_to_readme(path, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / path.name).write_bytes(path.read_bytes())


# Saves a PNG to out/<simulation>/<name>.png, also to docs/figures/ if the README shows it, then closes the figure so
# a long run doesn't pile them up.
def save_figure(figure, simulation, name, for_readme=False, out_root=OUT, figures_root=README_FIGURES):
    path = run_folder(simulation, out_root) / f"{name}.png"
    figure.savefig(path)
    pyplot.close(figure)
    if for_readme:
        copy_to_readme(path, figures_root)
    return path


# ffmpeg makes small, sharp .mp4 files; without it, matplotlib's Pillow writes a .gif (CLAUDE.md rule 12).
def animation_writer(ffmpeg_available):
    if ffmpeg_available:
        return "ffmpeg", ".mp4"
    return "pillow", ".gif"


# A README on GitHub plays a .gif, but not an .mp4 kept in the repo. Git keeps every version of it, so it is small:
# 800 pixels wide, 64 colours, and 12.5 frames a second, as a .gif counts its frames' times in hundredths of a second.
# The last frame holds for a second before it loops. Without ffmpeg the animation is already a .gif, copied as it is.
README_GIF_WIDTH = 800
README_GIF_FILTER = (f"fps=12.5,scale={README_GIF_WIDTH}:-1:flags=lanczos,split[a][b];"
                     "[a]palettegen=max_colors=64[colours];[b][colours]paletteuse=dither=none")
README_GIF_TIMEOUT = 60.0


def save_readme_gif(path, figures_root=README_FIGURES):
    if path.suffix == ".gif":
        copy_to_readme(path, figures_root)
        return
    figures = Path(figures_root)
    figures.mkdir(parents=True, exist_ok=True)
    subprocess.run([pyplot.rcParams["animation.ffmpeg_path"], "-v", "error", "-y", "-i", str(path),
                    "-vf", README_GIF_FILTER, "-loop", "0", "-final_delay", "100", str(figures / f"{path.stem}.gif")],
                   check=True, stdin=subprocess.DEVNULL, timeout=README_GIF_TIMEOUT)


# for_readme also makes the README's .gif. Every .mp4 is copied to docs/videos/, where the README and the simulations'
# pages link to it; a .gif made without ffmpeg isn't, as no link names one.
# progress_callback(frame, n_frames), if given, is called as each frame is written, so a long one can show its bar.
def save_animation(movie, figure, simulation, name, fps, for_readme=False, progress_callback=None,
                   ffmpeg_available=None, out_root=OUT,
                   figures_root=README_FIGURES, videos_root=VIDEOS):
    if ffmpeg_available is None:
        ffmpeg_available = animation.writers.is_available("ffmpeg")
    writer, suffix = animation_writer(ffmpeg_available)
    path = run_folder(simulation, out_root) / f"{name}{suffix}"
    movie.save(path, writer=writer, fps=fps, progress_callback=progress_callback)
    pyplot.close(figure)
    if suffix == ".mp4":
        copy_to_readme(path, videos_root)
    if for_readme:
        save_readme_gif(path, figures_root)
    return path
