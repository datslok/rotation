# The least a body must bend to start turning: three routes to the bound

Research and derivation for phase 1's third step (`ROADMAP.md`, branch `minimum-strain`). The brief predicts a peak strain of at least about αR² / 2v_s² when a body of size R is spun up with angular acceleration α, from the first crossing time R / v_s. This note derives that bound three ways, says what each needs, and checks the one-dimensional case numerically. Worked out Dec 6 2026. The derivations are Claude's unless a source is named, and are to be checked by the user; the choices they raise are the user's.

## The answer in short

- **The bound needs the push to come through the surface.** Push every particle in proportion to its distance from the axis and the body turns rigidly, with no strain at all. That is Grøn's program, which is why his strain didn't depend on α ([PRIOR_WORK.md](PRIOR_WORK.md)). A hand on a wheel, or a push on one particle, is the case the bound covers.
- **α means the torque over the moment of inertia, α = τ / I.** That holds exactly at every instant, since dL / dt = τ for central forces, and the simulations can measure it from L(t).
- **Three routes give three different bounds,** all proportional to αR² / v²:

| Route | What it uses | Bound in 1D (a rod of length ℓ) | Which speed | Strict? |
|---|---|---|---|---|
| **A: causality and momentum** | Nothing outruns v; dP / dt = F exactly | strain ≥ 2·x_rigid(ℓ / v) / ℓ, which is aℓ / v² for a steady push (the brief's version is half of that) | the fastest wave | Yes in 1D; in 2D only on average (Korn) |
| **B: the wave** | Linear elastic waves | mean strain at first arrival = Δv / v, which is aℓ / v² for a steady push | the wave that carries the push | Exact for linear waves |
| **C: the contact** | Hooke's law where the push enters | strain at the contact = a(t)ℓ / v², at every instant | shear, for a sideways push | Exact |

- **In Newton's world, C is the strongest, and it is textbook.** It is the stress the push needs to get through the surface: the quasi-static "acceleration stress" of Reid (1972). Causality isn't needed for it.
- **The relativistic bound needs route A.** A is the only route that uses causality alone, and it is the brief's argument, its ½ sharpened to 1 in 1D ("Route A made sharp", below). It holds strictly in 1D; in 2D it holds for the mean-square strain, with a constant that depends on the shape.
- **"Shear or compression" depends on the route.** C has shear for a sideways push; A has the fastest wave, which is compression.

## The setting

- **The body:** uniform, density ρ, thickness h in 2D. Its centre of mass is at the origin, its moment of inertia is I = ρh∫r² dA, and R is its size.
- **The push:** a force per unit length of boundary, h·t, on its surface only. t is the traction, the force per unit area of the side face. The torque is τ = h∮ r × t ds.
- **α ≡ τ / I:** the angular acceleration the body would have if it were rigid. Since dL / dt = τ holds exactly, ∫α dt = L / I, the spin the body ends with once it settles.

## Route C: the push must get through the surface

The material where the push enters carries all of it, at every instant, fast or slow.

- **In 1D:** a rod pushed at one end by F(t). Its end must carry the force, so its strain there is F / EA, where EA is the stiffness (Young's modulus times the cross-section). With a = F / M, M = μℓ the mass, μ the mass per length, and v² = EA / μ, that gives **strain at the end = a(t)ℓ / v²**, exactly, at every instant.
- **In 2D, for any shape:** the torque is at most h·t_max∮|r| ds, so the largest traction is t_max ≥ Iα / (h∮|r| ds). A sideways traction is a shear stress, with shear strain ε = t / 2G, where G = ρv_T² is the shear modulus and v_T the shear wave speed. So the **peak shear strain ≥ Iα / (2ρhv_T²∮|r| ds)**.
- **A disc, pushed evenly all round its rim:** this is the case with the smallest peak. ∮|r| ds = 2πR² and I = ½πρhR⁴, so the rim's shear stress is ρα R² / 4, and its shear strain is **ε_rθ ≥ αR² / 8v_T²**. This matches the quasi-static solution of the disc's equilibrium, ∂σ_rθ/∂r + 2σ_rθ/r = ρrα, taken regular at the centre: σ_rθ = ραr² / 4. The equation and its shaft-driven solution, ρα(R⁴/r² − r²) / 4, are in Stas, Ghimire & Ouerdane, [arXiv:2005.14634](https://arxiv.org/abs/2005.14634), eqs. 14–20 (read). The rim-driven form is derived here.
- **A push at one point is far worse.** All the force goes through one contact. In a lattice, a force F = Iα / R on one particle strains its bonds by about F / k, and I grows as R⁴ / a² (a is the spacing). That makes the peak strain grow as about αR³ / (a v²), **one power of R more than the brief's law** (an estimate, not simulated: the user chose the push round the rim).
- **What it shows:** in Newton's world a bound ∝ αR² / v² holds at every instant, for any push through the surface, with a prefactor set by the shape and the contact. It is ordinary elasticity: Reid's acceleration stresses.

## Route B: the wave carries the push

- **In 1D:** before the wave reaches the far end, all the momentum the push has given sits in the part the wave has crossed. Behind a wave front in a linear medium, strain = particle speed / v (Tomlin, NASA TM X-53714 (1968), [pdf](https://ntrs.nasa.gov/api/citations/19680010890/downloads/19680010890.pdf), its step-load solution read; Kolsky's textbook not read). Integrating across the rod at first arrival gives **mean strain = Δv / v**, where Δv is the rigid speed gained during one crossing. For a steady push, that is aℓ / v².
- **What it adds:** a strain spread over the whole body, not only at the contact, and set by the push's history over one crossing, not its value now.
- **In 2D:** the region the wave has crossed carries all of L = ∫τ dt, so it must turn faster than a rigid body would. That makes a bound plausible, but the wave relation doesn't hold point by point in 2D, so this route gives a scaling with an estimated prefactor, not a proof.

## Route A: nothing can know yet (the brief's argument)

- **In 1D, strictly:** until T = ℓ / v the far end hasn't moved. The centre of mass has moved exactly x_rigid(T) = ∫∫a dt dt, because dP / dt = F exactly. The far end's displacement is zero, so some point has moved at least x_rigid(T): the mean displacement of the moving part is x_rigid times M over the moving mass, which is at least x_rigid. Displacement changes only through strain along the rod, so the **peak strain ≥ x_rigid(ℓ / v) / ℓ**. For a steady push that is aℓ / 2v², the brief's ½.
- **The ½ is loose:** under a steady push the true mean strain is twice the bound (route B). A sharper argument closes the gap, still with nothing assumed about the material ("Route A made sharp", below).
- **In relativity:** the same steps go through with c, since nothing outruns light (a requirement on every viable model of matter; [SOUND_SPEED.md](SOUND_SPEED.md)), and dP / dt = F holds there too. So in 1D, **peak strain ≥ aℓ / 2c² for a steady push**, for any material, and aℓ / c² by the sharper argument if its mass is spread evenly. That is to leading order in v / c, with the centre of mass read as the centre of energy (to check).
- **In 2D, for rotation:** the same steps give a point displaced by at least (I / ρ∫|r| dA)·Θ, where Θ = ∫∫α dt dt is the rigid turn angle by time T. For a disc that point is ¾R·Θ. But turning to strain needs care: a patch can be displaced by turning without straining at all. The tool for this is **Korn's inequality**, which bounds how far a displacement can be from a rigid motion by the size of its strain. It holds for the mean square, with a constant that depends only on the shape, and fails point by point (Gmeineder et al., [arXiv:2307.16243](https://arxiv.org/abs/2307.16243), §1, read: "for p = 1, ∞ inequalities … do not hold"). So the 2D causal bound is on the root-mean-square strain, with Korn's constant in the prefactor.
- **Korn's constant:** Horgan, *SIAM Review* 37, 491 (1995), reviews it (abstract only). No value for a disc or a rectangle was found. For thin bodies it grows like 1 / thickness (Harutyunyan, [arXiv:1709.04572](https://arxiv.org/abs/1709.04572), abstract), so a thin rod's causal bound is weak.

## The 1D check

A throwaway chain of 100 and 400 particles, pushed at one end; the script is not in the repo.

| Push | Measured | Route | Predicted |
|---|---|---|---|
| Steady (a step) | mean strain at first arrival / (Δv / v) | B | 1 exactly; got 0.998 |
| Steady (a step) | mean strain at first arrival / (aℓ / 2v²) | A | ≥ 1; got 2.0 |
| Ramped (F ∝ t) | peak strain / (a(t)ℓ / v²) at first arrival | C | 1 exactly; got 1.000 |
| Ramped (F ∝ t) | mean strain at first arrival / (a(t)ℓ / v²) | B | ½ (Δv is half of aℓ / v here); got 0.500 |
| Steady (a step) | peak strain over 8 crossings / (aℓ / v²) | C | 1 in a continuum (Tomlin); got 1.27 to 1.50 |

- **The last row is a lattice effect.** A free bar under a step force never carries more than F / A in a continuum (Tomlin's solution). A lattice can't carry a sharp front, so the front rings behind it, at 1.27 to 1.50 times the continuum peak for both sizes.
- **Lesson for simulation 7:** smooth pushes, as the brief asks, or the ringing will be measured as strain.
- **A lattice is not strictly causal either:** its response far from the push is tiny but not zero before the front arrives. Route A holds in it only approximately (the tail falls off faster than exponentially, checked below).

## Route A made sharp, and the tail ahead of the front

Worked out Dec 7 2026, before the train; Claude's derivation, to be checked by the user.

- **The ½ can go: peak strain ≥ 2·x_rigid(T) / ℓ,** which is aℓ / v² for a steady push, twice the brief's. The far end hasn't moved at T = ℓ / v. If no part is strained by more than ε, a point at distance s from the far end has moved at most ε·s, so the centre of mass of a uniform row at most εℓ / 2. But it has moved x_rigid(T) exactly. Nothing about the material is used, only that the mass is spread evenly. The argument above was loose because it asked only that *some* point had moved x_rigid, not that the average had.
- **It can't be improved:** a smooth elastic row under a sudden steady push has the same strain, aℓ / v², everywhere at T (route B), so it sits exactly on the bound.
- **With a tail it stays exact** if the far end's own motion is taken off: peak strain ≥ 2(x_rigid − x_far) / ℓ, pure geometry.
- **The tail, checked.** An impulse on the end of a long row (m = k = 1, v = 1) gives particle n the speed J₂ₙ(2t) + J₂ₙ₊₂(2t) (the Bessel solution of a harmonic chain, [arXiv:1608.00616](https://arxiv.org/abs/1608.00616), search summary only; the free end by mirroring, derived here). At a fixed time, J_ν(z) goes as (ez / 2ν)^ν / √(2πν) for large ν ([DLMF 10.19.1](https://dlmf.nist.gov/10.19)), so far ahead it falls faster than exponentially. Near the front it is an Airy function whose width grows as n^⅓ (DLMF 10.19.8). Computed at t = 100, as a share of the largest speed then: 0.58 at the front, 0.04 five springs ahead, 7e-4 ten ahead, 1e-8 twenty ahead.
- **Dashpots let the news through early,** since they act at once between neighbours. A scratch row of N particles under a sudden steady push, at T = ℓ / v:

| N | c | The far end has moved, of x_rigid | Peak strain until T / (2·x_rigid / ℓ) | The same, the far end's motion taken off |
|---|---|---|---|---|
| 10 | 0 | 4.5 % | 1.35 | 1.42 |
| 10 | 0.5 | 20 % | 1.11 | 1.39 |
| 10 | 5 | 64 % | 0.85 | 2.35 |
| 10 | 50 | 93 % | 0.16 | 2.49 |
| 40 | 0 | 2.3 % | 1.29 | 1.32 |
| 40 | 0.5 | 13 % | 1.03 | 1.18 |
| 40 | 50 | 81 % | 0.54 | 2.91 |
| 160 | 0 | 1.1 % | 1.28 | 1.29 |
| 160 | 0.5 | 7.6 % | 1.01 | 1.09 |

- **So strong dashpots break the bound,** as they break its one assumption, the speed limit. Without dashpots the peak sits about 1.3 times above it, from the ringing behind a lattice's front, while the mean strain is 1.00 of it at N = 40 and 160.
- **Other pushes, N = 40, no dashpots,** over the bound: fading to nothing 1.80, rising over 0.3 crossings 1.44, growing steadily 3.00.
- **Prior work:** one more search found no bound of this form. Natário's rigid rod ([arXiv:1406.0634](https://arxiv.org/abs/1406.0634), search summary only) is pushed by a constant force with a compression wave at c, so it could test the relativistic version exactly.

## What it means for simulation 7

The user chose the wheel for C and a row pushed lengthwise for A ([SHOWING.md](../SHOWING.md)); how bonds break is in `docs/THEORY.md`.

- **Which bound to test.** C is sharp and exact, but it is textbook and is set by the contact. A is the causal one, the only one that carries over to c; it is sharp in 1D, and in 2D it is proven only on average.
- **The wheel: the brief's line isn't a floor for slow pushes** *(derived here, Dec 7 2026, then simulated: at R = 16 the brief's line is 1.33 of ⅓ αR²; a gentle push gave 1.05, a sudden one 1.25 with weak dashpots and 1.69 with none)*. In the lattice v_T² = 3/8 and v_L² = 9/8. Route C's rim strain, αR² / 8v_T², is then ⅓ αR², and the brief's αR² / 2v_L² is 4/9 αR². A push that grows slowly strains the wheel by route C's value only, so it ends up below the brief's line. Nothing is violated: route A bounds the strain by the turn angle reached in the first crossing, which is tiny for a slow push, and in 2D only on average.
- **A lattice wheel is not a smooth disc** (a scratch check, Dec 7 2026: the static balance solved, no time steps, equal sideways forces on every particle with fewer than 6 bonds). The largest bond strain over ⅓ αR², at R = 5, 8, 12 and 16: 0.67, 0.91, 0.96, 1.05, with R from the wheel's own I, R² = 2I / M. So ⅓ αR² is the smooth disc's floor, and small wheels fall below it; the likely reason is that their outermost springs sit well inside the rim (the largest strain at r = 4.0 for R = 5; a reading, not checked). Sharing the force by arc length instead changes it by at most 0.02. Larger wheels, R = 20, 24 and 30: 1.16, 1.12, 1.14, from the jagged rim. Further in the smooth law holds at each spring's own distance r: between 0.6 R and 0.8 R the most stretched springs have 0.99 to 1.06 of ⅓ αr², at every size.
- **How to push.** A push on one particle tests C's αR³ law; a push spread over the rim tests the αR² law. A torque on every particle tests nothing (zero strain), which is a useful control.
- **What is still possibly new.** Route C with v ≤ c is textbook elasticity plus a causal cap on the modulus. Route A in relativity, a bound from causality alone that holds for every material, was not found in the sources checked ([PRIOR_WORK.md](PRIOR_WORK.md)). In 1D it is three lines long, so it may well be in a textbook not yet read.
