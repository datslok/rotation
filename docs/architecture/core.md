# The shared core

Covers: `rotation/lattice.py`, `tests/test_lattice.py`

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

## Tests

`tests/test_lattice.py`: the dumbbell's two masses and one bond of the given length; the 40 × 6 rod's counts, every bond of length 1 to 1e-12, each bond listed once, lower index first, in order; six neighbours away from the edges; the bonds equal to every pair one spacing apart, found by brute force; and exactly 3 zero modes of the rigidity matrix, so the rod moves freely only as a rigid body ([research/LATTICE.md](../research/LATTICE.md)).
