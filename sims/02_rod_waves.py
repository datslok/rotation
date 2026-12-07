"""Simulation 2's wave, split in two: its small push again, its dashpots switching on, drawn once by how much
each slice of the rod is stretched and once by how much it is bent (docs/SHOWING.md, "stretching and bending").

What it shows: the push sends two waves. A faint stretching wave runs ahead, at the bar speed 1 (docs/research/
LATTICE.md); the big bending wave, the one that turns the rod, comes behind it.

Run from the repo root: python -I tools/visible_run.py --timeout 200 sims/02_rod_waves.py
Writes out/02_rod_waves/: the animation, a few of its frames as PNGs, and a CSV of each run.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import measure, output, panels, runs  # noqa: E402

SIMULATION = "02_rod_waves"
NAME = "stretching_and_bending"

rod = runs.load_simulation("02_rod.py")

# Three crossings of the stretching wave, at half the other animations' clock: it would pass in about a second there.
UNTIL = 120.0
FRAME_EVERY = 0.5
FPS = 30
STILLS = (5.0, 20.0, 30.0, 45.0, 100.0)
# Drawn with dashpots that switch on, the user's idea (docs/SHOWING.md): each stays off until its spring has been
# stretched or squeezed this much, so it smears the sound front less, and then calms the ripples behind it. Picked by
# eye, and set by the push, so a small push twice as hard gives the same picture twice as large. The wave's speed is
# measured with the usual ones, always on.
SWITCH_ON_STRAIN = 0.005 * rod.J_SMALL
# The stretching is fainter, so its colours are this many times more sensitive.
STRETCH_SENSITIVITY = 25.0
# The colours are read in millionths of a bond's length: 100 is a metre stretched by a tenth of a millimetre.
MILLIONTHS = 1e6
SCALE_LABEL = "squeezed − / stretched +\n(millionths of its length)"
# The bar speed, √(E/ρ) = a√(k/m): how fast a long stretching wave runs along a thin strip.
V_BAR = 1.0
# The stretching wave's speed is fitted to when its peak passes these places: past the push's own mess, and before the
# far end's reflection meets it.
FIT_FROM, FIT_TO = 10.0, 30.0
# Places along the rod whose strain goes in the CSV.
PLACES = (10.0, 20.0, 30.0)


def run(label, switch_on_strain=None):
    wave = rod.run_wave(rod.J_SMALL, rod.C_WAVE, UNTIL, FRAME_EVERY, label, switch_on_strain)
    split = [measure.stretch_and_bend(wave["rest"], wave["bonds"], strains) for strains in wave["strains"]]
    y = wave["rest"][:, 1] - np.mean(wave["rest"][:, 1])
    return wave | {"x": split[0][0], "stretch": np.array([stretch for _, stretch, _ in split]),
                   "curvature": np.array([curvature for _, _, curvature in split]), "half_height": np.max(y)}


# When the strain is largest at each place.
def peak_times(times, strain):
    return times[np.argmax(np.abs(strain), axis=0)]


def fitted_speed(x, arrival):
    chosen = (x >= FIT_FROM) & (x <= FIT_TO)
    return 1.0 / np.polyfit(x[chosen], arrival[chosen], 1)[0]


def write_numbers(wave, name):
    columns = [("t", "sqrt(m/k)", wave["times"])]
    for place in PLACES:
        at = int(np.argmin(np.abs(wave["x"] - place)))
        columns += [(f"stretch_x{place:.0f}", "1", wave["stretch"][:, at]),
                    (f"bend_top_row_x{place:.0f}", "1", wave["curvature"][:, at] * wave["half_height"])]
    output.write_csv(output.run_folder(SIMULATION) / f"{name}.csv", columns)


# Every bond takes the colour of its place in the rod: the slice's stretch, or its bend at that height.
def animate(wave):
    centres = wave["rest"][wave["bonds"]].mean(axis=1)
    height = centres[:, 1] - np.mean(wave["rest"][:, 1])
    stretch = np.array([np.interp(centres[:, 0], wave["x"], values) for values in wave["stretch"]])
    bend = np.array([np.interp(centres[:, 0], wave["x"], values) * height for values in wave["curvature"]])
    limit = np.quantile(np.abs(bend), rod.STRAIN_QUANTILE)
    drawn = np.array([output.magnified_positions(wave["rest"], positions, wave["masses"], rod.MAGNIFY)
                      for positions in wave["frames"]])
    front = rod.V_L * wave["times"]
    front = np.where(front <= wave["rest"][:, 0].max(), front, np.nan)
    shared = {"frames": drawn, "readouts": [""] * len(drawn), "front": (front, "sound front")}
    both = [
        (f"Stretching: what top and bottom do alike. Faint and fast (colours {STRETCH_SENSITIVITY:.0f}× more "
         f"sensitive).", shared | {"strains": MILLIONTHS * stretch,
                                 "scale": (MILLIONTHS * limit / STRETCH_SENSITIVITY, SCALE_LABEL)}),
        ("Bending: what top and bottom do oppositely. Big and slow: this is what turns the rod.",
         shared | {"strains": MILLIONTHS * bend, "scale": (MILLIONTHS * limit, SCALE_LABEL)}),
    ]
    note = (f"One run, drawn twice: J = {rod.J_SMALL} straight up on the lower left corner, c = {rod.C_WAVE}. Motion "
            f"drawn {rod.MAGNIFY:.0f}× larger. Red stretched, blue squeezed.\nThe strain along the rod, fitted slice "
            f"by slice as stretch + bend × height; shear is not shown.\nEach dashpot "
            f"switches on once its spring has changed by {MILLIONTHS * SWITCH_ON_STRAIN:.0f} millionths, a value we "
            f"picked: they calm the ripples and smear the front less.\n{rod.CROSSING_NOTE}")
    return panels.animate_panels(both, wave["bonds"], wave["times"], None, SIMULATION, NAME,
                                 "One push, two waves.", note, STILLS, FPS, height=7.0, clock=rod.crossings_clock)


# Plain ASCII: the Windows console can't print Greek letters.
def report(wave):
    stretch_peaks = peak_times(wave["times"], wave["stretch"])
    bend_peaks = peak_times(wave["times"], wave["curvature"])
    speed = fitted_speed(wave["x"], stretch_peaks)
    print(f"with the dashpots always on, c = {rod.C_WAVE}:")
    print(f"stretching wave's speed: predicted {V_BAR:.3f} (bar speed), measured {speed:.3f}")
    middle = int(np.argmin(np.abs(wave["x"] - 20.0)))
    stretch = np.max(np.abs(wave["stretch"][:, middle]))
    bend = np.max(np.abs(wave["curvature"][:, middle])) * wave["half_height"]
    print(f"at x = 20: stretching peaks at t = {stretch_peaks[middle]:.1f} with {stretch:.2e}, "
          f"bending at t = {bend_peaks[middle]:.1f} with {bend:.2e}, {bend / stretch:.0f} times larger")


def main():
    measured = run("dashpots always on")
    write_numbers(measured, f"{NAME}_always_on")
    report(measured)
    drawn = run("dashpots switching on", SWITCH_ON_STRAIN)
    write_numbers(drawn, NAME)
    print(f"wrote {animate(drawn)}")


if __name__ == "__main__":
    main()
