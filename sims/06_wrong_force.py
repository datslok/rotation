"""Simulation 6, the wrong force law, first as "three universes": the rod of simulation 2 and its hard push, under
three sets of laws, side by side in one animation (docs/SHOWING.md, "three universes").

- Our universe's way: central springs, signals at a finite speed. The rod bends, then turns.
- Newton's ideal rigid body, an idealisation: infinitely stiff, no speed limit. It turns at once, at J·d / I.
- "Fully rigid relativity", an invented law: every particle gets an equal share of the push at once, so the body
  slides as a block and never turns. It keeps momentum, and the angular momentum the push put in vanishes.

A rigid body needs a push that crosses it in no time, in the second and third alike: neither has a speed limit. With
angular momentum kept, it turns at once; one that never turns costs angular momentum. Each panel reads out its largest
spring force: how the push gets around is where the three differ most.

The invented law lives here only, never in the shared package (.claude/rules/physics.md).

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/06_wrong_force.py
Writes out/06_wrong_force/: the animation, and a few of its frames as PNGs to look at.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import measure, panels, predict, runs  # noqa: E402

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
    # The springs' pull, k × stretch; every rest length is 1, so k × strain. The dashpots' is left out.
    for panel in (wave, shared):
        largest = rod.K * np.max(np.abs(panel["strains"]), axis=1)
        panel["force_texts"] = [f"{force:.5f}" for force in largest]
    omega = J_d / measure.moment_of_inertia(rest, masses)
    steady = np.max(np.abs(predict.steady_spin_forces(rest, masses, bonds, omega, rod.K)))
    newton["force_texts"] = [f"infinite at the push, then {steady:.5f}"] * len(times)

    corner = rest[[rod.PUSHED]]
    wave["arrows"] = newton["arrows"] = (corner, 3.0, "the push, at t = 0: all of it on the corner")
    shared["arrows"] = (rest, 0.8, f"the push, at t = 0: 1/{len(rest)} of it on every particle, through no bond "
                                   f"(arrows not to scale)")
    titles = [
        "Our universe's way: central springs, signals at a finite speed. It bends, then turns.",
        "Newton's ideal rigid body (an idealisation: infinitely stiff, no speed limit). It turns at once.",
        '"Fully rigid relativity" (invented law, push felt everywhere at once). It slides, never turns.',
    ]
    return {"times": times, "bonds": bonds, "J_d": J_d, "panels": list(zip(titles, [wave, newton, shared]))}


# Adding 0.0 turns a rounded −0.0 into 0.0.
def L_text(L, J_d, decimals):
    return f"angular momentum L = {round(L, decimals) + 0.0:.{decimals}f}   (the push's J·d = {J_d:.{decimals}f})"


def animate(world):
    J_d, bodies = world["J_d"], world["panels"]
    for _, panel in bodies:
        panel["readouts"] = [f"largest spring force: {force}\n{L_text(L, J_d, 3)}"
                             for force, L in zip(panel["force_texts"], panel["L"])]
    limit = np.quantile(np.abs(bodies[0][1]["strains"]), rod.STRAIN_QUANTILE)
    note = (f"The same push on each: J = {rod.J_HARD} straight up on the lower left corner, at true scale; "
            f"c = {rod.C_WAVE}. Time in units of √(m/k).")
    return panels.animate_panels(bodies, world["bonds"], world["times"], limit, SIMULATION, "three_universes",
                                 "Three universes, one push.", note, STILLS, rod.FPS, height=9.0)


def main():
    print(f"wrote {animate(universes())}")


if __name__ == "__main__":
    main()
