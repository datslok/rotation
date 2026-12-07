"""Simulation 2's settling: the rod's far end whips, calms down, and ends up turning with the rest (docs/METHOD.md,
"Two times").

What it shows: the rod has all its angular momentum from the instant of the push, yet its far end turns with it only
once the wobble has died, at the spin J·d / I. Almost all the push's energy goes into wobble, and from there into heat;
the rigid motion keeps a small, fixed share. The modes predict the whole settling, with no time step.

Run from the repo root: python -I tools/visible_run.py --timeout 120 sims/02_rod_settling.py
Writes out/02_rod_settling/: three figures and their CSV; the far end's spin also goes to docs/figures/ for the README.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, lattice, measure, modes, output, predict, runs  # noqa: E402

SIMULATION = "02_rod_settling"

rod = runs.load_simulation("02_rod.py")

# Strong dashpots, where the settled state is the point (docs/METHOD.md, "The damping strength"). The spin-up time
# depends on them, so every figure prints c.
C_SETTLE = 50.0
# Past settling: the modes put the wobble under the line at 871, and "settled" waits half a bending period, 161, more.
UNTIL = 1100.0
SAMPLE_EVERY = 0.5
# The far end's own spin is a fit to its last 5 columns, and spun up means within 10 % of J·d / I for good (the user's
# choices, docs/METHOD.md).
FAR_COLUMNS = 5
SPUN_UP_BAND = 0.1
# The far end's figure stops here: later it stays within 1 % of the line.
DRAW_OMEGA_UNTIL = 600.0


# The time the wobble went under the settled line for good, and the time that counts as settled, half a slowest period
# later; None while the run is too short to tell.
def settled_times(times, wobble, pushed_energy, wait):
    below_since = None
    for t, energy in zip(times, wobble):
        below_since = measure.time_below_line(below_since, t, energy, measure.SETTLED_FRACTION * pushed_energy)
        if below_since is not None and t - below_since >= wait:
            return below_since, t
    return None


def run():
    wave = rod.run_wave(rod.J_SMALL, C_SETTLE, UNTIL, SAMPLE_EVERY, "settling", joint_dashpots=True)
    rest, masses, bonds, times = wave["rest"], wave["masses"], wave["bonds"], wave["times"]
    rest_lengths = forces.rest_lengths(rest, bonds)
    J = rod.J_SMALL * rod.DIRECTION
    lever = rest[rod.PUSHED] - measure.centre_of_mass(rest, masses)
    J_d_over_I = predict.omega_from_impulse(lever, J, measure.moment_of_inertia(rest, masses))
    from_modes = predict.velocities_from_modes(rest, wave["velocities"][0], masses, bonds, rod.K, C_SETTLE, times)
    at_rest = np.broadcast_to(rest, from_modes.shape)
    far = lattice.last_columns(rod.N_ALONG, rod.N_ACROSS, FAR_COLUMNS)
    pushed_energy = measure.kinetic_energy(wave["velocities"][0], masses)

    def shares(energy, frames, velocities):
        return np.array([energy(*state, masses) for state in zip(frames, velocities)]) / pushed_energy

    result = {
        "t": times,
        "L": wave["L"] / predict.omega_from_impulse(lever, J, 1.0),
        "omega_far": measure.omegas(wave["frames"], wave["velocities"], masses, far) / J_d_over_I,
        "omega_far_modes": measure.omegas(at_rest, from_modes, masses, far) / J_d_over_I,
        "omega_whole": measure.omegas(wave["frames"], wave["velocities"], masses, slice(None)) / J_d_over_I,
        "rigid": shares(measure.rigid_energy, wave["frames"], wave["velocities"]),
        "wobble": shares(measure.wobble_energy, wave["frames"], wave["velocities"]),
        "wobble_modes": shares(measure.wobble_energy, at_rest, from_modes),
        "springs": np.array([measure.spring_energy(positions, bonds, rest_lengths, rod.K)
                             for positions in wave["frames"]]) / pushed_energy,
    }
    # Nothing else takes energy out, so what is missing is what the dashpots have turned into heat.
    result["heat"] = 1.0 - result["rigid"] - result["wobble"] - result["springs"]
    rigid = predict.rigid_velocities_after_impulse(rest, masses, rod.PUSHED, J)
    # The far half's share of L, about the point where the centre rested, as in 02_rod_arrival.py but settled.
    centre = measure.centre_of_mass(rest, masses)
    half = rest[:, 0] > centre[0]
    for name, positions, velocities in (("far_half", wave["frames"][-1], wave["velocities"][-1]),
                                        ("far_half_predicted", rest, rigid)):
        L_half = measure.angular_momentum_about(centre, positions[half], velocities[half], masses[half])
        result[name] = L_half / predict.omega_from_impulse(lever, J, 1.0)
    wait = modes.slowest_wobble_period(rest, masses, bonds, rod.K) / 2.0
    result["rigid_predicted"] = measure.kinetic_energy(rigid, masses) / pushed_energy
    result["spun_up"] = measure.last_time_outside(times, result["omega_far"], 1.0, SPUN_UP_BAND)
    result["spun_up_modes"] = measure.last_time_outside(times, result["omega_far_modes"], 1.0, SPUN_UP_BAND)
    result["settled"] = settled_times(times, result["wobble"], 1.0, wait)
    result["settled_modes"] = settled_times(times, result["wobble_modes"], 1.0, wait)
    return result


COLUMNS = [("t", "sqrt(m/k)"), ("L", "of J d"), ("omega_far", "of J d / I"), ("omega_far_modes", "of J d / I"),
           ("omega_whole", "of J d / I"), ("rigid", "of the push's energy"), ("wobble", "of the push's energy"),
           ("wobble_modes", "of the push's energy"), ("springs", "of the push's energy"),
           ("heat", "of the push's energy")]


def settings_note():
    return f"J = {rod.J_SMALL} on the lower left corner, strong dashpots c = {C_SETTLE:g}.\n{rod.CROSSING_NOTE}"


def draw_omega(result):
    figure, axes = output.new_figure()
    crossings = result["t"] / rod.CROSSING
    spun_up = result["spun_up"] / rod.CROSSING
    axes.axhspan(1.0 - SPUN_UP_BAND, 1.0 + SPUN_UP_BAND, color=output.GRID, label="within 10 % of J·d / I")
    axes.plot(crossings, result["omega_whole"], color=output.SERIES[1],
              label="the whole rod, L / I (simulated)", **output.MEASURED_STYLE)
    # The two agree too closely to tell apart, so the measured line goes underneath, wider.
    axes.plot(crossings, result["omega_far"], color=output.SERIES[0], linewidth=4.0, alpha=0.6,
              label="the far end (simulated)")
    axes.plot(crossings, result["omega_far_modes"], color=output.TEXT, label="the far end (predicted from the modes)",
              **output.PREDICTED_STYLE)
    axes.axvline(spun_up, color=output.TEXT_SECONDARY, linestyle=":",
                 label=f"spun up: {spun_up:.1f} crossings (simulated)")
    axes.set_xlim(0.0, DRAW_OMEGA_UNTIL / rod.CROSSING)
    axes.set_xlabel("time since the push (sound crossings)", color=output.TEXT)
    axes.set_ylabel("spin ω (1 is J·d / I, the rigid body's)", color=output.TEXT)
    axes.set_title("The far end whips, calms down, and ends up turning with the rod", loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="lower right")
    output.add_settings_note(figure, f"{settings_note()}\nThe far end is the last {FAR_COLUMNS} columns. Weaker "
                                     f"dashpots take longer to calm it.\n"
                                     f"It stirs before 1 crossing because dashpots this strong pass the push on ahead "
                                     f"of the sound wave.")
    return output.save_figure(figure, SIMULATION, "far_end_spin", for_readme=True)


def draw_energy(result):
    figure, axes = output.new_figure()
    crossings = result["t"] / rod.CROSSING
    for name, label, colour in (("heat", "heat in the dashpots", output.SERIES[1]),
                                ("rigid", "sliding and turning as one", output.SERIES[0]),
                                ("wobble", "wobble", output.SERIES[2]),
                                ("springs", "stretched springs", output.SERIES[3])):
        axes.semilogy(crossings, 100.0 * np.maximum(result[name], 1e-300), color=colour, label=f"{label} (simulated)",
                      **output.MEASURED_STYLE)
    axes.axhline(100.0 * result["rigid_predicted"], color=output.TEXT, label="Newton's rigid rod (predicted)",
                 **output.PREDICTED_STYLE)
    axes.semilogy(crossings, 100.0 * np.maximum(result["wobble_modes"], 1e-300), color=output.TEXT, linestyle=":",
                  label="wobble (predicted from the modes)")
    axes.axhline(100.0 * measure.SETTLED_FRACTION, color=output.TEXT_SECONDARY, linewidth=0.8,
                 label="the line for \"settled\"")
    axes.set_xlim(0.0, crossings[-1])
    axes.set_ylim(1e-8, 1e3)
    axes.yaxis.set_major_formatter(lambda percent, _: f"{percent:.8f}".rstrip("0").rstrip("."))
    axes.set_xlabel("time since the push (sound crossings)", color=output.TEXT)
    axes.set_ylabel("share of the push's energy (%)", color=output.TEXT)
    axes.set_title(f"Only {100.0 * result['rigid'][-1]:.1f} % of the push's energy ends up moving the rod as one",
                   loc="left", color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="center left", bbox_to_anchor=(1.0, 0.5))
    output.add_settings_note(figure, settings_note())
    return output.save_figure(figure, SIMULATION, "energy_split")


def draw_L(result):
    figure, axes = output.new_figure()
    axes.plot(result["t"] / rod.CROSSING, 100.0 * result["L"], color=output.SERIES[0], linewidth=4.0, alpha=0.6,
              label="the whole rod (simulated)")
    axes.axhline(100.0, color=output.TEXT, label="J·d (predicted)", **output.PREDICTED_STYLE)
    axes.set_xlim(0.0, result["t"][-1] / rod.CROSSING)
    axes.set_ylim(0.0, 120.0)
    axes.set_xlabel("time since the push (sound crossings)", color=output.TEXT)
    axes.set_ylabel("angular momentum (% of the push's J·d)", color=output.TEXT)
    drift = np.max(np.abs(result["L"] - 1.0))
    axes.set_title(f"The dashpots take the wobble, never the turning: L off J·d by at most {drift:.0e}", loc="left",
                   color=output.TEXT)
    axes.legend(frameon=False, fontsize=8, loc="lower right")
    output.add_settings_note(figure, settings_note())
    return output.save_figure(figure, SIMULATION, "angular_momentum")


# Plain ASCII: the Windows console can't print Greek letters.
def report(result):
    print(f"spun up at t = {result['spun_up']}, {result['spun_up'] / rod.CROSSING:.2f} crossings; "
          f"the modes give {result['spun_up_modes']}")
    print(f"wobble under the line for good, and settled: {result['settled']}; the modes give {result['settled_modes']}")
    far = result["omega_far"]
    print(f"the far end's spin, of J d / I: from {far.min():.3f} to {far.max():.3f}; at the end {far[-1]:.6f}")
    if result["settled"] is not None:
        print(f"  once settled: {far[result['t'] == result['settled'][1]][0]:.6f}")
    print(f"  furthest from the modes: {np.max(np.abs(far - result['omega_far_modes'])):.1e}")
    print(f"the whole rod's, L / I: {result['omega_whole'].min():.6f} to {result['omega_whole'].max():.6f}")
    print(f"energy as rigid motion: {100 * result['rigid'][-1]:.4f} %, predicted {100 * result['rigid_predicted']:.4f} %")
    print(f"at the end: wobble {result['wobble'][-1]:.1e}, springs {result['springs'][-1]:.1e}, "
          f"heat {100 * result['heat'][-1]:.4f} %")
    print(f"the far half's share of L at the end: {100 * result['far_half']:.4f} %, "
          f"predicted {100 * result['far_half_predicted']:.4f} %")
    for t in (5.0, 20.0, rod.CROSSING, 100.0):
        n = int(np.argmin(np.abs(result["t"] - t)))
        print(f"  heat by t = {result['t'][n]}: {100 * result['heat'][n]:.1f} %")
    print(f"L: off J d by at most {np.max(np.abs(result['L'] - 1.0)):.1e}")


def main():
    result = run()
    folder = output.run_folder(SIMULATION)
    output.write_csv(folder / "settling.csv", [(name, unit, result[name]) for name, unit in COLUMNS])
    report(result)
    for path in (draw_omega(result), draw_energy(result), draw_L(result)):
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
