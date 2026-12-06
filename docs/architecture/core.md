# The shared core

Covers: `rotation/lattice.py`, `tests/test_lattice.py`, `rotation/forces.py`, `rotation/vectors.py`, `tests/test_forces.py`

The package `rotation/` holds the physics every simulation shares, as plain functions on numpy arrays, so each one ports to Caracal function for function. This file grows with phase 2: the lattices now; forces, the integrator and the measurements as they are built.

## The arrays

- **Positions** `(N, 2)` and **masses** `(N,)`, float64, in the units of [THEORY.md](../THEORY.md): mass 1, spacing 1.
- **Bonds** `(B, 2)`, int64 index pairs, lower index first. A bond is just the two particles it joins; its rest length comes from the starting positions, so the lattice builders need not return it.

## The lattices

`rotation/lattice.py` builds the two bodies of the brief.

- **`dumbbell(length)`:** two unit masses on the x axis, `length` apart, joined by one bond.
- **`triangular_rod(n_along, n_across)`:** `n_across` rows of `n_along` unit masses. Particle p sits at row p // n_along and column p % n_along; a row is √3/2 above the one below, and odd rows are shifted half a spacing right, so every neighbour is one spacing away. Particle 0 is at the origin; the measurements find the centre of mass, so nothing is centred here.
- **Bonds by construction, in a fixed order** (rule 10): for each particle in turn, its right-hand neighbour, then its upper-left and upper-right ones. From an even row these are columns c − 1 and c of the row above; from an odd row, c and c + 1. A distance search would find the same bonds, but its order would depend on how the search runs.
- **The 40 × 6 rod** of simulation 2 has 240 particles and 629 bonds: 39 per row and 79 between each pair of rows.

## The forces

`rotation/forces.py` holds every internal force, all central: along the line between a bond's two ends, equal and opposite ([THEORY.md](../THEORY.md)).

- **`rest_lengths`, `bond_lengths`, `bond_strain`:** a body starts unstressed, its rest lengths taken from its starting shape. Strain is the stretch as a fraction of the rest length, positive when stretched.
- **`spring_forces(positions, bonds, rest, k)`:** each bond pulls with k (ℓ − ℓ₀) along itself, one k for the whole body (the user's choice). The per-particle sums use `np.add.at`, which adds the bonds in their listed order, so they round the same way every run.
- **`dashpot_kick(positions, velocities, masses, group, c, tau)`:** the dashpots are not a force but the splitting step chosen in [research/INTEGRATOR.md](../research/INTEGRATOR.md). With positions held fixed, each bond's stretching speed is multiplied by exactly exp(−c (1/mᵢ + 1/mⱼ) τ), through an equal and opposite impulse along the bond. It returns new velocities and changes nothing it is given.
- **A group shares no particle,** or a bond's kick would see velocities another bond had already changed, and the result would depend on the order. Such a group goes at once, vectorised; a group that breaks the rule is refused with a `ValueError`. Splitting the bonds into groups, and their order, belongs to the integrator.

`rotation/vectors.py` has the one 2D cross product, `cross(a, b)` = a_x b_y − a_y b_x, on single vectors or row by row; every torque and angular momentum uses it.

## Tests

`tests/test_forces.py`: the cross product; strain; no force in the starting shape; a stretched dumbbell pulling with k × stretch and a squeezed one pushing; no net force or torque about two points on a jiggled rod (a fixed seed); a dashpot kick keeping momentum and angular momentum to rounding, slowing the stretching by exactly the predicted factor, unequal masses included, and leaving sideways motion and a rigid spin alone; a group with a shared particle refused.

`tests/test_lattice.py`: the dumbbell's two masses and one bond of the given length; the 40 × 6 rod's counts, every bond of length 1 to 1e-12, each bond listed once, lower index first, in order; six neighbours away from the edges; the bonds equal to every pair one spacing apart, found by brute force; and exactly 3 zero modes of the rigidity matrix, so the rod moves freely only as a rigid body ([research/LATTICE.md](../research/LATTICE.md)).
