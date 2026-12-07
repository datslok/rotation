"""Simulation 1, the dumbbell: two unit masses joined by one spring, one of them pushed sideways (docs/THEORY.md,
simulation 1; README.md).

What it shows: angular momentum L enters at the instant of the push and then stays put; the far mass feels no
sideways force at first, only once the bond has tilted and stretched; ω is J·d / I the moment the push lands, since
nothing lies between the masses, and what wobbles is the spring breathing as the masses fly outward. ω settles at
L / I of the stretched shape, below the brief's J·d / I of the shape at rest.

Run from the repo root: nice -n 10 .venv/Scripts/python -I sims/01_dumbbell.py
Writes out/01_dumbbell/: dumbbell.csv and three figures, also copied to docs/figures/ for the README.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import forces, integrator, lattice, measure, modes, output, predict  # noqa: E402
from rotation.progress import report_progress, start_progress  # noqa: E402
from rotation.vectors import cross  # noqa: E402

SIMULATION = "01_dumbbell"

# The body, in the units of docs/THEORY.md: unit masses, spacing 1, k = 1, so one unit of time is √(m/k).
LENGTH = 1.0
K = 1.0
# Weak damping, so about 5 breathing wobbles show before it settles (the user's choice, docs/SHOWING.md).
C = 0.1
# The push: J = 0.1 straight up on the right mass, which turns the dumbbell anticlockwise, so ω > 0.
J = 0.1
PUSH = np.array([0.0, J])
PUSHED = 1
FAR = 0
# The body rests until the push, so the figures show L stepping up from 0.
PUSH_AT = 2.0
# The breathing's period is 2π / √2 ≈ 4.4; 0.01 is well under the brief's 0.05 √(m/k), and resolves the far
# mass's first force, which the t² and t³ laws describe only for t well below 1.
DT = 0.01
# A run still breathing at this time has lost its damping; it settles near t = 80.
LONGEST = 400.0
# The far mass's early force is drawn on log-log axes up to this long after the push.
EARLY_UNTIL = 1.0

COLUMNS = [
    ("t", "sqrt(m/k)"),
    ("L", "m a^2 sqrt(k/m)"),
    ("omega", "sqrt(k/m)"),
    ("length", "a"),
    ("far_force_along", "k a"),
    ("far_force_sideways", "k a"),
    ("wobble_energy", "k a^2"),
]


# Steps the dumbbell from rest, pushes it at PUSH_AT, and goes on until settled (docs/METHOD.md, "Settled"). Every
# step's numbers are kept. Returns them as arrays, with the predictions they are compared against.
def run(dt=DT):
    positions, masses, bonds = lattice.dumbbell(LENGTH)
    rest = forces.rest_lengths(positions, bonds)
    velocities = np.zeros_like(positions)
    groups = integrator.dashpot_groups(bonds)
    spring = forces.spring_forces(positions, bonds, rest, K)
    no_force = np.zeros_like(positions)
    # "Along" is the rod's direction at rest, from the far mass towards the pushed one; "sideways" is across it.
    along = (positions[PUSHED] - positions[FAR]) / LENGTH
    lever = positions[PUSHED] - measure.centre_of_mass(positions, masses)
    I_rest = measure.moment_of_inertia(positions, masses)
    wait = modes.slowest_wobble_period(positions, masses, bonds, K) / 2.0

    push_step = round(PUSH_AT / dt)
    most_steps = round(LONGEST / dt)
    rows = {name: [] for name, _ in COLUMNS}
    line = None
    below_since = None
    settled_at = None
    L_pushed = None
    progress = start_progress(most_steps)
    for n in range(most_steps + 1):
        t = n * dt
        if n == push_step:
            velocities = integrator.impulse(velocities, masses, PUSHED, PUSH)
            L_pushed = measure.angular_momentum(positions, velocities, masses)
            line = measure.SETTLED_FRACTION * measure.kinetic_energy(velocities, masses)
        wobble = measure.wobble_energy(positions, velocities, masses)
        rows["t"].append(t)
        rows["L"].append(measure.angular_momentum(positions, velocities, masses))
        rows["omega"].append(measure.rigid_fit(positions, velocities, masses)[1])
        rows["length"].append(forces.bond_lengths(positions, bonds)[0])
        rows["far_force_along"].append(np.dot(spring[FAR], along))
        rows["far_force_sideways"].append(cross(along, spring[FAR]))
        rows["wobble_energy"].append(wobble)
        if line is not None:
            below_since = measure.time_below_line(below_since, t, wobble, line)
            if below_since is not None and t - below_since >= wait:
                settled_at = t
                break
        positions, velocities, spring = integrator.step(
            positions, velocities, spring, masses, bonds, rest, K, C, dt, groups, no_force, no_force)
        report_progress(progress, n, "dumbbell")
    report_progress(progress, most_steps, "dumbbell")

    result = {name: np.array(values) for name, values in rows.items()}
    result["masses"] = masses
    result["L_pushed"] = L_pushed
    # dL/dt = (r − R) × F, so an impulse puts in the lever arm crossed with J (docs/THEORY.md, step 2).
    result["L_predicted"] = cross(lever, PUSH)
    result["settled_at"] = settled_at
    result["omega_rest_shape"] = predict.omega_from_impulse(lever, PUSH, I_rest)
    result["omega_settled_shape"] = predict.dumbbell_settled_omega(L_pushed, masses, K, LENGTH)
    return result


def settings_note():
    return (f"J = {J}, c = {C}, k = {K}, m = 1, length {LENGTH}, dt = {DT}; time in units of √(m/k). "
            f"Measured: solid. Predicted: dashed or dotted.")


def plot_L(result):
    figure, axes = output.new_figure()
    t = result["t"]
    predicted = np.where(t < PUSH_AT, 0.0, result["L_predicted"])
    after = t >= PUSH_AT
    drift = np.max(np.abs(result["L"][after] - result["L_pushed"])) / result["L_pushed"]
    # The two agree to 1e-14, so the measured line goes underneath, wider, and the dashes show on top of it.
    axes.plot(t, result["L"], color=output.SERIES[0], label="measured L", linestyle="-", linewidth=4.0)
    axes.plot(t, predicted, color=output.TEXT, label="predicted: 0, then J·d at the push", **output.PREDICTED_STYLE)
    axes.set_xlabel("time t")
    axes.set_ylabel("angular momentum L about the centre of mass")
    axes.set_title(f"L steps up at the push and stays: largest drift after it {drift:.1e} of J·d", color=output.TEXT,
                   loc="left")
    axes.legend(loc="center right", frameon=False)
    output.add_settings_note(figure, settings_note())
    return output.save_figure(figure, SIMULATION, "dumbbell_L", for_readme=True)


def plot_omega(result):
    figure, axes = output.new_figure()
    after = result["t"] >= PUSH_AT
    t = result["t"][after]
    rest_shape = result["omega_rest_shape"]
    settled_shape = result["omega_settled_shape"]
    axes.plot(t, result["omega"][after], color=output.SERIES[0], label="measured ω = L / I, the bond's turning rate",
              **output.MEASURED_STYLE)
    axes.axhline(rest_shape, color=output.TEXT_SECONDARY, label="predicted J·d / I, shape at rest",
                 **output.PREDICTED_STYLE)
    axes.axhline(settled_shape, color=output.SERIES[1], label="predicted L / I of the settled, stretched shape (L = J·d)",
                 **output.PREDICTED_STYLE)
    axes.set_xlabel("time t (ω = 0 before the push at t = 2)")
    axes.set_ylabel("spin ω")
    final = result["omega"][-1]
    axes.set_title(f"ω starts at J·d / I, breathes, and settles {1 - final / rest_shape:.2%} below it",
                   color=output.TEXT, loc="left")
    axes.legend(loc="lower right", frameon=False)
    output.add_settings_note(figure, settings_note())
    return output.save_figure(figure, SIMULATION, "dumbbell_omega", for_readme=True)


def plot_far_force(result):
    figure, axes = output.new_figure()
    since = result["t"] - PUSH_AT
    early = (since > 0.0) & (since <= EARLY_UNTIL + DT / 2.0)
    s = since[early]
    predicted_along, predicted_sideways = predict.dumbbell_far_force_early(J, 1.0, K, LENGTH, s)
    # Measured lines wide and underneath, as they match the predictions closely early on; the dashes go on top.
    axes.loglog(s, result["far_force_along"][early], color=output.SERIES[0], label="measured, along the rod",
                linestyle="-", linewidth=4.0, alpha=0.6)
    axes.loglog(s, predicted_along, color=output.TEXT, label="predicted k J²t² / 2ℓ, slope 2",
                **output.PREDICTED_STYLE)
    axes.loglog(s, result["far_force_sideways"][early], color=output.SERIES[1], label="measured, sideways",
                linestyle="-", linewidth=4.0, alpha=0.6)
    axes.loglog(s, predicted_sideways, color=output.TEXT, label="predicted k J³t³ / 2ℓ², slope 3",
                linestyle=":", linewidth=1.6)
    # Direct labels, so the two forces are told apart without the legend.
    for force, name in ((result["far_force_along"][early], "along the rod"),
                        (result["far_force_sideways"][early], "sideways")):
        axes.annotate(name, (s[1], force[1]), textcoords="offset points", xytext=(6, -10), va="top",
                      color=output.TEXT, fontsize=9)
    axes.set_xlabel("time since the push, t − 2")
    axes.set_ylabel("spring force on the far mass")
    axes.set_title("The far mass gets no force at the push (both exactly 0), then sideways only as t³",
                   color=output.TEXT, loc="left")
    axes.legend(loc="lower right", frameon=False)
    output.add_settings_note(figure, settings_note())
    return output.save_figure(figure, SIMULATION, "dumbbell_far_force", for_readme=True)


# Printed in plain ASCII: the Windows console writes cp1252, which has no Greek letters.
def report(result):
    after = result["t"] >= PUSH_AT
    drift = np.max(np.abs(result["L"][after] - result["L_pushed"])) / result["L_pushed"]
    final = result["omega"][-1]
    print(f"settled at t = {result['settled_at']}")
    print(f"L: predicted J*d = {result['L_predicted']:.17g}, measured {result['L_pushed']:.17g}, "
          f"largest drift {drift:.1e}")
    for name, predicted in (("rest shape", result["omega_rest_shape"]),
                            ("settled shape", result["omega_settled_shape"])):
        print(f"final omega {final:.10g} against the {name}'s {predicted:.10g}: {final / predicted - 1:+.3e}")
    since = result["t"] - PUSH_AT
    for s in (0.0, 0.01, 0.1, 1.0):
        n = int(np.argmin(np.abs(since - s)))
        along, sideways = predict.dumbbell_far_force_early(J, 1.0, K, LENGTH, since[n])
        print(f"far force at t - 2 = {since[n]:.2f}: along {result['far_force_along'][n]:.5e} (predicted "
              f"{along:.5e}), sideways {result['far_force_sideways'][n]:.5e} (predicted {sideways:.5e})")


def main():
    result = run()
    folder = output.run_folder(SIMULATION)
    output.write_csv(folder / "dumbbell.csv", [(name, unit, result[name]) for name, unit in COLUMNS])
    for path in (plot_L(result), plot_omega(result), plot_far_force(result)):
        print(f"wrote {path}")
    report(result)


if __name__ == "__main__":
    main()
