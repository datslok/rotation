"""Simulation 2's wave, split in two: the same run as its small push, drawn once by how much each slice of the rod is
stretched and once by how much it is bent (docs/SHOWING.md, "stretching and bending").

What it shows: the push sends two waves. A faint stretching wave runs ahead, at the bar speed 1 (docs/research/
LATTICE.md); the big bending wave, the one that turns the rod, comes behind it.

Run from the repo root: python -I tools/visible_run.py --timeout 200 sims/02_rod_waves.py
Writes out/02_rod_waves/: two animations (both waves in one rod, and split in two panels), a few of their frames as
PNGs, and the CSV.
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
# The stretching is so much fainter that its colours are this many times more sensitive.
STRETCH_SENSITIVITY = 50.0
# In the one-rod version the two share the rod, so the stretching is turned up less, or its ripples near the push would
# cover the bending.
ONE_ROD_SENSITIVITY = 25.0
# The bar speed, √(E/ρ) = a√(k/m): how fast a long stretching wave runs along a thin strip.
V_BAR = 1.0
# The stretching wave's speed is fitted to when its peak passes these places: past the push's own mess, and before the
# far end's reflection meets it.
FIT_FROM, FIT_TO = 10.0, 30.0
# Places along the rod whose strain goes in the CSV.
PLACES = (10.0, 20.0, 30.0)


def run():
    wave = rod.run_wave(rod.J_SMALL, rod.C_WAVE, UNTIL, FRAME_EVERY, "small push")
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


def write_numbers(wave):
    columns = [("t", "sqrt(m/k)", wave["times"])]
    for place in PLACES:
        at = int(np.argmin(np.abs(wave["x"] - place)))
        columns += [(f"stretch_x{place:.0f}", "1", wave["stretch"][:, at]),
                    (f"bend_top_row_x{place:.0f}", "1", wave["curvature"][:, at] * wave["half_height"])]
    output.write_csv(output.run_folder(SIMULATION) / f"{NAME}.csv", columns)


# What both animations share: the rod's magnified motion and the v_L mark.
def moving_rod(wave):
    drawn = np.array([output.magnified_positions(wave["rest"], positions, wave["masses"], rod.MAGNIFY)
                      for positions in wave["frames"]])
    front = rod.V_L * wave["times"]
    front = np.where(front <= wave["rest"][:, 0].max(), front, np.nan)
    return {"frames": drawn, "readouts": [""] * len(drawn), "front": (front, "v_L·t")}


# Both waves in one rod, a colour each. A slice takes its colour by how strongly it is stretched or squeezed, and how
# strongly it is bent, so signs are left to the split version.
def animate_one_rod(wave):
    x = wave["rest"][wave["bonds"]].mean(axis=1)[:, 0]
    stretch = np.array([np.interp(x, wave["x"], np.abs(values)) for values in wave["stretch"]])
    bend = np.array([np.interp(x, wave["x"], np.abs(values)) for values in wave["curvature"]]) * wave["half_height"]
    limit = np.quantile(bend, rod.STRAIN_QUANTILE)
    blue, orange = output.SERIES[:2]
    colours = output.two_wave_colours(stretch * ONE_ROD_SENSITIVITY / limit, bend / limit, blue, orange)
    legend = [(blue, f"stretched or squeezed (shown {ONE_ROD_SENSITIVITY:.0f}× stronger)"), (orange, "bent")]
    note = (f"J = {rod.J_SMALL} straight up on the lower left corner, c = {rod.C_WAVE}. Motion drawn "
            f"{rod.MAGNIFY:.0f}× larger. Full orange: a strain of {limit:.1e} at the edge; dark: both at once.\n"
            f"v_L: the fastest wave the springs carry. The dashpots smear the front, so a faint squeeze shows ahead "
            f"of it.")
    panel = moving_rod(wave) | {"colours": colours, "legend": legend}
    return panels.animate_panels([("The faint fast wave runs ahead; the big slow one turns the rod.", panel)],
                                 wave["bonds"], wave["times"], None, SIMULATION, "two_waves_one_rod",
                                 "One push, two waves.", note, STILLS, FPS, height=4.4)


# Every bond takes the colour of its place in the rod: the slice's stretch, or its bend at that height.
def animate_split(wave):
    centres = wave["rest"][wave["bonds"]].mean(axis=1)
    height = centres[:, 1] - np.mean(wave["rest"][:, 1])
    stretch = np.array([np.interp(centres[:, 0], wave["x"], values) for values in wave["stretch"]])
    bend = np.array([np.interp(centres[:, 0], wave["x"], values) * height for values in wave["curvature"]])
    limit = np.quantile(np.abs(bend), rod.STRAIN_QUANTILE)
    shared = moving_rod(wave)
    both = [
        (f"Stretching: what top and bottom do alike. Faint and fast (colours {STRETCH_SENSITIVITY:.0f}× more "
         f"sensitive).", shared | {"strains": stretch, "scale": (limit / STRETCH_SENSITIVITY, "strain: stretching")}),
        ("Bending: what top and bottom do oppositely. Big and slow: this is what turns the rod.",
         shared | {"strains": bend, "scale": (limit, "strain: bending")}),
    ]
    note = (f"One run, drawn twice: J = {rod.J_SMALL} straight up on the lower left corner, c = {rod.C_WAVE}. Motion "
            f"drawn {rod.MAGNIFY:.0f}× larger. Red stretched, blue squeezed.\nThe strain along the rod, fitted slice "
            f"by slice as stretch + bend × height; shear is not shown.\nv_L: the fastest wave the springs carry. The "
            f"dashpots smear the front, so a faint squeeze shows ahead of it.")
    return panels.animate_panels(both, wave["bonds"], wave["times"], None, SIMULATION, NAME,
                                 "One push, two waves.", note, STILLS, FPS, height=7.0)


# Plain ASCII: the Windows console can't print Greek letters.
def report(wave):
    stretch_peaks = peak_times(wave["times"], wave["stretch"])
    bend_peaks = peak_times(wave["times"], wave["curvature"])
    speed = fitted_speed(wave["x"], stretch_peaks)
    print(f"stretching wave's speed: predicted {V_BAR:.3f} (bar speed), measured {speed:.3f}")
    middle = int(np.argmin(np.abs(wave["x"] - 20.0)))
    stretch = np.max(np.abs(wave["stretch"][:, middle]))
    bend = np.max(np.abs(wave["curvature"][:, middle])) * wave["half_height"]
    print(f"at x = 20: stretching peaks at t = {stretch_peaks[middle]:.1f} with {stretch:.2e}, "
          f"bending at t = {bend_peaks[middle]:.1f} with {bend:.2e}, {bend / stretch:.0f} times larger")


def main():
    wave = run()
    write_numbers(wave)
    report(wave)
    print(f"wrote {animate_one_rod(wave)}")
    print(f"wrote {animate_split(wave)}")


if __name__ == "__main__":
    main()
