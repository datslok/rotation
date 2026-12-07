"""A body stepped from a given start, its positions and bond strains kept at regular times for drawing: what an
animation needs, shared by every simulation that animates (docs/architecture/core.md).
"""

import importlib.util
from pathlib import Path

import numpy as np

from rotation import forces, integrator, measure
from rotation.progress import report_progress, start_progress

SIMS = Path(__file__).resolve().parents[1] / "sims"


# A simulation script as a module, so another script or a test can use its constants and functions. Its name starts
# with a digit (01_dumbbell.py), which an import statement can't name, so it is loaded by path.
def load_simulation(file_name):
    spec = importlib.util.spec_from_file_location(Path(file_name).stem, SIMS / file_name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Where each group's bonds sit in the body's list of bonds, so a mark per bond can be read group by group.
def group_indices(bonds, groups):
    number = {tuple(bond): index for index, bond in enumerate(bonds.tolist())}
    return [np.array([number[tuple(bond)] for bond in group.tolist()]) for group in groups]


# The groups with only the bonds marked on. A bond's dashpot acts in full or not at all, along the bond, so L is kept.
def groups_on(groups, indices, on):
    kept = [group[on[index]] for group, index in zip(groups, indices)]
    return [group for group in kept if len(group)]


# Steps the body from its start until `until`, keeping the positions, the velocities and every bond's strain each
# `every` time units.
# The rest lengths come from the starting positions, so the body must start unstressed. A short push goes into the
# starting velocities; one that lasts is outside_force, a function from the time to every particle's force. Each step
# averages it over the step's two ends, so where it jumps it should give the mean of the two sides.
# With switch_on_strain, each dashpot starts off, and stays on from when its spring is first stretched or squeezed that
# much (docs/SHOWING.md, "dashpots that switch on"); "dashpots_on" says which are, frame by frame.
# With joint_dashpots, they are solved together (integrator.joint_step), as strong ones must be; all are then on.
def run_frames(positions, velocities, masses, bonds, k, c, dt, until, every, progress_label,
               switch_on_strain=None, joint_dashpots=False, outside_force=None):
    if joint_dashpots and switch_on_strain is not None:
        raise ValueError("dashpots that switch on can't be solved together: their matrix is made once")
    rest = forces.rest_lengths(positions, bonds)
    groups = integrator.dashpot_groups(bonds)
    indices = group_indices(bonds, groups)
    on = np.full(len(bonds), switch_on_strain is None)
    spring = forces.spring_forces(positions, bonds, rest, k)
    no_force = np.zeros_like(positions)
    outside_now = outside_next = no_force if outside_force is None else outside_force(0.0)
    half_matrix = forces.joint_dashpot_matrix(positions, masses, bonds, c, dt / 2) if joint_dashpots else None
    steps_per_frame = round(every / dt)
    n_frames = round(until / every) + 1
    frames = np.zeros((n_frames, len(positions), 2))
    frame_velocities = np.zeros_like(frames)
    strains = np.zeros((n_frames, len(bonds)))
    dashpots_on = np.zeros((n_frames, len(bonds)), dtype=bool)
    L = np.zeros(n_frames)
    progress = start_progress(n_frames - 1)
    if switch_on_strain is not None:
        on = np.abs(forces.bond_strain(positions, bonds, rest)) >= switch_on_strain
    active = groups_on(groups, indices, on)
    for frame in range(n_frames):
        frames[frame] = positions
        frame_velocities[frame] = velocities
        strains[frame] = forces.bond_strain(positions, bonds, rest)
        L[frame] = measure.angular_momentum(positions, velocities, masses)
        dashpots_on[frame] = on
        report_progress(progress, frame, progress_label)
        if frame == n_frames - 1:
            break
        for step in range(frame * steps_per_frame, (frame + 1) * steps_per_frame):
            if outside_force is not None:
                outside_now, outside_next = outside_next, outside_force((step + 1) * dt)
            if joint_dashpots:
                positions, velocities, spring = integrator.joint_step(
                    positions, velocities, spring, masses, bonds, rest, k, dt, half_matrix, outside_now,
                    outside_next)
                continue
            positions, velocities, spring = integrator.step(
                positions, velocities, spring, masses, bonds, rest, k, c, dt, active, outside_now, outside_next)
            if switch_on_strain is not None:
                on = on | (np.abs(forces.bond_strain(positions, bonds, rest)) >= switch_on_strain)
                active = groups_on(groups, indices, on)
    return {"times": np.arange(n_frames) * every, "frames": frames, "velocities": frame_velocities,
            "strains": strains, "dashpots_on": dashpots_on, "L": L}
