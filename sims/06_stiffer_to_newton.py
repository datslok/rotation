"""Simulation 6's second animation: the same small push on simulation 2's rod, on a rod 100 times stiffer, on Newton's
ideal rigid body, and under the invented even split (docs/LIMIT.md).

What it shows: stiffer bodies bend less and sooner, and approach Newton's, keeping the push's angular momentum all the
way. The even split isn't at the end of that road: it slides, and the angular momentum is gone.

Run from the repo root: python -I tools/visible_run.py --timeout 300 sims/06_stiffer_to_newton.py
Writes out/06_stiffer_to_newton/: the animation, a few of its frames as PNGs, and the CSV; one frame also goes to
docs/figures/ for the README.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import integrator, lattice, measure, output, panels, predict, runs  # noqa: E402

SIMULATION = "06_stiffer_to_newton"
NAME = "stiffer_to_newton"

# Simulation 2's rod, small push and magnification; the invented law lives in simulation 6's first script only.
rod = runs.load_simulation("02_rod.py")
universes = runs.load_simulation("06_wrong_force.py")

# 100 times stiffer: every wave 10 times faster.
K_STIFF = 100.0 * rod.K
# Half the frames of the other animations at half the rate, so the clock runs as fast and the drawing takes half the
# time.
FRAME_EVERY = 2.0
FPS = 15
STILLS = (0.0, 20.0, 70.0, 150.0, 320.0)
# The frame the README shows: the soft rod clearly bent, the turn clearly visible.
README_STILL = 150.0


# The body pushed on its corner, with springs of stiffness k. The dashpots and the time step follow √k, so a stiffer
# body is the same body on a faster clock: the same damping per wobble, the same steps per wobble.
def run_springs(body, J, k, until, every):
    positions, masses, bonds = body
    faster = np.sqrt(k / rod.K)
    velocities = integrator.impulse(np.zeros_like(positions), masses, rod.PUSHED, J)
    return runs.run_frames(positions, velocities, masses, bonds, k, rod.C_WAVE * faster, rod.DT / faster, until,
                           every, f"k = {k:g}")


def run():
    body = lattice.triangular_rod(rod.N_ALONG, rod.N_ACROSS)
    rest, masses, bonds = body
    J = rod.J_SMALL * rod.DIRECTION
    J_d = predict.omega_from_impulse(rest[rod.PUSHED] - measure.centre_of_mass(rest, masses), J, 1.0)
    soft = run_springs(body, J, rod.K, rod.ANIMATE_UNTIL, FRAME_EVERY)
    stiff = run_springs(body, J, K_STIFF, rod.ANIMATE_UNTIL, FRAME_EVERY)
    times = soft["times"]
    newton = {"frames": np.array([predict.rigid_body_after_impulse(rest, masses, rod.PUSHED, J, t) for t in times]),
              "strains": np.zeros_like(soft["strains"]), "L": np.full(len(times), J_d)}
    even = runs.run_frames(rest, universes.share_the_push(np.zeros_like(rest), masses, J), masses, bonds, rod.K,
                           rod.C_WAVE, rod.DT, rod.ANIMATE_UNTIL, FRAME_EVERY, "even split")
    bodies = {"soft": soft, "stiff": stiff, "newton": newton, "even": even}
    for motion in bodies.values():
        motion["bend"] = np.array([np.max(np.linalg.norm(measure.deformation(rest, positions, masses), axis=1))
                                   for positions in motion["frames"]])
        motion["angle"] = np.array([measure.best_fit_turn(rest, positions, masses)[1]
                                    for positions in motion["frames"]])
    return {"times": times, "rest": rest, "masses": masses, "bonds": bonds, "J_d": J_d, "bodies": bodies}


def write_numbers(result):
    columns = [("t", "sqrt(m/k)", result["times"])]
    for name, motion in result["bodies"].items():
        columns += [(f"L_{name}", "m a^2 / sqrt(m/k)", motion["L"]), (f"bend_{name}", "a", motion["bend"]),
                    (f"angle_{name}", "rad", motion["angle"])]
    output.write_csv(output.run_folder(SIMULATION) / f"{NAME}.csv", columns)


def animate(result):
    titles = {
        "soft": "Springs, k = 1. Simulated: it bends, then turns.",
        "stiff": "Springs, k = 100. Simulated: the same bending, 10× smaller and 10× sooner.",
        "newton": "Newton's ideal rigid body, from its formula: the limit the springs are heading for.",
        "even": "The invented even split (\"fully rigid relativity\"): not where they are heading. It never turns.",
    }
    drawn_bodies = []
    for name, motion in result["bodies"].items():
        drawn = np.array([output.magnified_positions(result["rest"], positions, result["masses"], rod.MAGNIFY)
                          for positions in motion["frames"]])
        # The angle stays out of the readout: the whole-body fit matches Newton's even while the far end is at rest.
        readouts = [f"largest bend: {bend:.5f}\n{universes.L_text(L, result['J_d'], 4)}"
                    for bend, L in zip(motion["bend"], motion["L"])]
        drawn_bodies.append((titles[name], {"frames": drawn, "strains": motion["strains"], "readouts": readouts}))
    limit = np.quantile(np.abs(result["bodies"]["soft"]["strains"]), rod.STRAIN_QUANTILE)
    note = (f"The same push on each: J = {rod.J_SMALL} straight up on the lower left corner. Motion drawn "
            f"{rod.MAGNIFY:.0f}× larger; numbers and colours are the true ones.\nDashpots c = {rod.C_WAVE}·√k. "
            f"Time in units of √(m/k) of the k = 1 rod. Bend: the farthest any particle is from the rigid shape, "
            f"in spacings.")
    return panels.animate_panels(drawn_bodies, result["bonds"], result["times"], limit, SIMULATION, NAME,
                                 "Stiffer and stiffer, towards Newton.", note, STILLS, FPS, height=11.0)


# The soft rod's bend at 10 t over the stiff one's at t: the same moment of the same bending. The two largest bends
# wouldn't do: the stiff rod's passes between two frames.
def bend_ratios(bodies):
    faster = round(np.sqrt(K_STIFF / rod.K))
    soft = bodies["soft"]["bend"][faster::faster]
    return soft / bodies["stiff"]["bend"][1:len(soft) + 1]


# Plain ASCII: the Windows console can't print Greek letters.
def report(result):
    bodies = result["bodies"]
    print(f"the push's J d = {result['J_d']:.6f}")
    for name, motion in bodies.items():
        print(f"{name:7s} L at the end {motion['L'][-1]:.6f}   largest bend in a frame {np.max(motion['bend']):.6f}   "
              f"turned {np.degrees(motion['angle'][-1]):.5f} degrees")
    ratios = bend_ratios(bodies)
    print(f"bend at matching moments, k = 1 over k = 100: predicted 10, measured {np.min(ratios):.3f} to "
          f"{np.max(ratios):.3f}")


def main():
    result = run()
    write_numbers(result)
    report(result)
    print(f"wrote {animate(result)}")
    still = output.run_folder(SIMULATION) / f"{NAME}_t{README_STILL:03.0f}.png"
    output.copy_to_readme(still, output.README_FIGURES)


if __name__ == "__main__":
    main()
