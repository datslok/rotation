# The far end's spin-up: a whip, not a ramp

Research before simulation 2 (`ROADMAP.md`, phase 3; branch `spin-up-research`). `THEORY.md` predicted that the far end's own ω first reaches J·d / I at a fixed fraction of the slowest bending period, the fraction to be derived first. Deriving it showed the far end's ω doesn't ramp up to J·d / I at all: it whips, at up to 30 times J·d / I either way, and the crossing "first reaches" picks out is a moment in the middle of the whip. Derived and measured Dec 6 2026; units m = a = k = 1.

## The answer in short

- **The far end's ω is the rigid spin plus one cosine per mode.** For a small push the lattice is linear, and the far end's ω (the slide-and-turn fit to its last 5 columns) is linear in the velocities. So after an impulse it is exactly J·d / I plus Σ wₙ cos(ωₙ t), one term per mode, with the weights wₙ from the push's share of each mode. At t = 0 the terms cancel the rigid part, to 2e-19: the far end starts still.
- **No single mode carries it.** On the 40 × 6 rod pushed on a corner, the six largest weights are each 4 to 5 times J·d / I, at periods from 24 to 128; the slowest bending mode (period 321) is not among them.
- **The far end whips.** Within the first 1.5 bending periods its ω swings from −30 to +22 times J·d / I (linear modes, undamped), and still from −17 to +7 at c = 0.5 (stepped). It flicks the right way first (past J·d / I at t = 44, 5 times it at 54), then swings hard the wrong way (−30 near t = 70).
- **So "first reaches J·d / I" is not a spin-up time.** It is the first moment the far end moves in earnest: t = 43.7 from the modes (0.136 of the bending period, not the quarter a single mode gives), 43.85 stepped at c = 0, 48.0 at c = 0.5, 89.5 at c = 5. Just before, the linear curve peaks at 0.999 of the line, so a slightly different push would cross a whole wobble earlier. It is fragile, and it moves with c, unlike `THEORY.md`'s "barely depends on weak damping".
- **The far end turns with the body only as the wobble dies,** at a rate set by the dashpots.

## Why: a sharp push is mostly wobble

An impulse J on one mass m at the end of a uniform body of mass M and length ℓ gives the rigid motion a speed J / M and a spin J (ℓ/2) / (Mℓ²/12) = 6J / (Mℓ). Its kinetic energy is J² / 2M from the slide plus 3J² / 2M from the turn, so 4J² / 2M in all, against the push's J² / 2m. **The rigid motion takes 4m / M of the push's energy** *(derived here)*; the rest goes into wobble.

| Push, on the 40 × 6 rod (M = 240) | 4m / M | Rigid share, from the modes | Far end's ω / (J·d / I), first 1.5 bending periods |
|---|---|---|---|
| One corner particle | 1.7 % | 1.62 % | −29.7 to +22.4 |
| The same J spread over the end column (6 particles) | 10 % | 9.52 % | −25.2 to +12.2 |

Spreading the push helps the energy split but hardly the whip: the far end's motion is still mostly bending waves, many times larger than the final spin, until the dashpots remove them. This is the physics, not a flaw of the measure: a body pushed at one end carries most of the push as deformation, and turns rigidly only once that has gone.

## How it was computed

- **Modes:** the 480 × 480 stiffness matrix of the 40 × 6 rod (`rotation/modes.py`), unit masses, so its eigenvectors are the modes; 0.05 s.
- **The push's weights:** the push's velocity projected on each mode; each mode's share of the far end's ω is the patch fit to that mode's velocity. The 3 rigid motions' shares add up to J·d / I to 2e-12.
- **Stepped runs** (the shared integrator, dt = 0.05, J = 0.01 on corner 0) agree with the modes at c = 0 (first reach 43.85 against 43.71, the step of 0.05 between checks).
- Scripts in the session's scratchpad, not kept: the numbers above are their output.

## What it changes

The spin-up time's definition (the user's choice in `THEORY.md`, "Two times") rests on "first reaches", which this shows to be a crossing inside the whip. The user chose B the same day: the last time the far end's ω is more than 10 % from J·d / I, predicted from the modes with the dashpots ([THEORY.md](../THEORY.md), "Two times").
