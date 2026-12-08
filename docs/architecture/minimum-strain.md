# Simulation 7, the least a body must bend

Covers: `sims/07_wheel_strain.py`, `sims/07_breaking.py`, `sims/07_train.py`, `tests/test_wheel_strain.py`, `tests/test_breaking.py`, `tests/test_train.py`

The wheel, the breaking wheel and the train. How a script is laid out, and simulations 1 to 6: [simulations.md](simulations.md). The bounds they test: [MINIMUM_STRAIN.md](../research/MINIMUM_STRAIN.md).

## Simulation 7, the wheel's bend

`sims/07_wheel_strain.py` ([SHOWING.md](../SHOWING.md), "Simulation 7"), about two minutes (`python -I tools/visible_run.py --timeout 300 sims/07_wheel_strain.py`): three figures, their CSVs and an animation.

- **`growth`** is the push's strength, up as sin² and then steady; **`turned`** is how far a rigid wheel has turned by then, so the push turns along.
- **Times are in crossings,** R / v_T, rim to centre; R is the smooth disc's with the same mass and I. Tiny pushes only, α = 1e-10: the bend grows in step with α, and the stretch from spinning stays out of it.
- **`measure.local_bend`** gives each particle's shear strain from its own bonds, for the figure inside the wheel and the animation's colours; the other figures take the most stretched spring.
- **The animation** draws the particles as dots and the lattice's straight rows through the centre as spokes.

| | Predicted | Simulated |
|---|---|---|
| Inside, 0.3 R to 0.8 R: K in K α r² / v_T² | ⅛ for a smooth disc, 0.1258 solved exactly | 0.1257 |
| Inside, the power of r | 2, 1.988 | 1.991 |
| Largest stretch over ⅓ αR², growing over 10 crossings, R = 16 | 1, 1.0519 | 1.0526 (no dashpots 1.0529) |
| The same at R = 5, 8, 12 | 1, 0.6649, 0.9122, 0.9592 | 0.6657, 0.9132, 0.9598 |
| Its power of R, 5 to 16 | 2, 2.379 | 2.378 |

Growing over 0, 0.3, 1 and 3 crossings it is 1.251, 1.230, 1.150 and 1.057 with weak dashpots, and 1.686, 1.560, 1.160 and 1.056 with none.

## Simulation 7, breaking the wheel

`sims/07_breaking.py`, a little over two minutes (`python -I tools/visible_run.py --timeout 300 sims/07_breaking.py`): a figure, three CSVs and an animation. The wheel, its push and c = 0.5 come from `sims/07_wheel_strain.py`.

- **`spin_up`** has its own loop, as the breaking rule stays out of the shared package. `whole`, true or false per bond, says which springs are left; their dashpots go with them.
- **The push** grows steadily (`strength`), reaching bending's limit after 3 crossings, and is held from the first snap on. α is read at that snap.
- **`turned_further`** draws the whole body's best-fit turn 20 times larger, rigidly, so cracks and gaps stay true.
- **`predicted_snap`** adds the stretch from spinning, which grows as ω², to the bending's.

| α at the first snap | Bending alone, solved exactly | Smooth disc, 8 v_T² / R² × 0.1 % | Simulated |
|---|---|---|---|
| R = 5 | 1.801e-4 | 1.197e-4 | 1.825e-4 |
| R = 8 | 4.951e-5 | 4.517e-5 | 4.985e-5 |
| R = 12 | 2.195e-5 | 2.105e-5 | 2.201e-5 |
| R = 16 | 1.111e-5 | 1.169e-5 | 1.115e-5 |
| Its power of R | −2.379 | −2 | −2.388 |

Growing over 0.3, 1, 2, 3, 5 and 10 crossings at R = 16, as a share of bending alone: 1.166, 1.000, 0.999, 1.003, 0.988, 0.946 (with spinning, predicted 1.000, 0.999, 0.997, 0.994, 0.983, 0.944).

## Simulation 7, the train

`sims/07_train.py` ([SHOWING.md](../SHOWING.md), "The train"), some 90 seconds (`python -I tools/visible_run.py --timeout 200 sims/07_train.py`): three figures, four CSVs and an animation. A straight row pushed lengthwise on its first particle, a = F / M = 1e-8, followed for one crossing, ℓ / v.

- **`PUSHES`** holds each push's strength over the crossing, and how far it takes a rigid row by then, X. Squeezes are shares of the least one, 2X / ℓ, so a push is compared with its own minimum.
- **`first_crossing`** gives the largest squeeze of any spring at any moment, the average one at the end, and how far the centre and the far end have moved.
- **`smooth_over_least`** is a smooth elastic row's largest squeeze, at the pushed end.
- **The dashpot runs use dt = 0.002:** at c = 50 and dt = 0.05 the spring beside a steady push came out 60 % too squeezed. From c = 5 on the dashpots are solved together.
- **The animation** has the switching dashpots, its threshold half of aℓ / v², and shares its colours with the wheel.

| Particles, push, dashpots | Smooth row | Largest squeeze | Average at the end | The far end has moved, of X |
|---|---|---|---|---|
| 10, sudden, c = 0 | 1 | 1.353 | 1.027 | 4.5 % |
| 20 | 1 | 1.307 | 1.009 | 3.2 % |
| 40 | 1 | 1.287 | 1.001 | 2.3 % |
| 80 | 1 | 1.278 | 0.998 | 1.6 % |
| 160 | 1 | 1.275 | 0.998 | 1.1 % |
| 40, rising over 0.3 crossings | 1.376 | 1.438 | 1.181 | 0.1 % |
| 40, fading to nothing | 1.5 | 1.796 | 0.753 | 3.3 % |
| 40, growing all the way | 3 | 2.998 | 1.498 | 0.2 % |

With 10 particles, a sudden push and c = 0.5, 1, 2, 5, 10, 20 and 50, the largest squeeze is 1.111, 1.109, 1.072, 0.851, 0.591, 0.359 and 0.164, and the far end has moved 20, 31, 44, 64, 76, 86 and 93 % of X.

## Tests

`tests/test_train.py`, on 10 particles: the row by hand; each push's X as its strength added up twice; the smooth row's squeeze by hand; the centre moving as Newton says, dashpots or not; the least squeeze holding in every run once the far end's own motion is taken off; without dashpots the far end waiting and every squeeze above the least; at c = 50 below half of it; a growing push squeezing as a smooth row; half the time step giving the same squeeze.

`tests/test_breaking.py`, on a wheel of radius 5: only a stretched spring snaps, and for good; the push grows, then is held, and its turn is that added up twice; the first snap at the slow solution's α, the same with half the time step; spinning bringing it forward; L equal to what the push gave while the wheel tears; a weaker push leaving it whole.

`tests/test_wheel_strain.py`, on a wheel of radius 5: the push's growth, and the turn as that added up twice; L following the torque while the wheel turns, with no slide; an even shear giving its own strain in every direction; a crossing; the radius by mass; twice the push, twice the bend; a gentle push at the exact solution and a sudden one above it, dashpots or not; the brief's line by hand.
