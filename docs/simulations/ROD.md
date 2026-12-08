# Simulation 2: the rod

One unit of time is √(m/k) ([MEASURED.md](../MEASURED.md)).

A body with something in the middle: 240 particles in a long thin lattice, 40 along and 6 across, each joined to its neighbours by springs. Push one corner, and the far end can only find out through the springs in between.

[![A bending wave crosses the rod, the far end whips, and the rod starts to turn](../figures/rod_wave_magnified.gif)](https://datslok.github.io/rotation/videos/rod_wave_magnified.mp4)

▶ [Watch it larger, as a video](https://datslok.github.io/rotation/videos/rod_wave_magnified.mp4)

The push goes up on the lower left corner. Red springs are stretched, blue ones squeezed. The near end bends first, while the far end lies still; then the bend arrives, the far end whips about, and the rod begins to turn. The motion is drawn 100 times larger than it is, because at its true size the rod hardly seems to move.

Time is counted in *sound crossings*: one is the time the fastest sound in the rod needs from end to end.

## The turning comes later than the sound

The push sends out two waves. A faint one, stretching and squeezing, runs ahead at about the speed of sound. The big one is a bend, and it is slower.

▶ [Watch the two waves, drawn apart](https://datslok.github.io/rotation/videos/stretching_and_bending.mp4)

The faint one gets to the far end on time. The far corner has moved 1 % as far as a rigid rod's would in one crossing after 0.99 crossings, where the speed of sound predicts 1. How sharp that moment is depends on how small a movement counts: a ten-thousandth of a percent is there at 0.80, and 10 % only at 1.27.

But the turning travels with the bend:

![The whole rod has the push's angular momentum at once; its far half gets its share late](../figures/far_half_share.png)

The rod as a whole has all of the push's angular momentum from the first instant, as the dumbbell did. Its far half has none. A rigid rod's far half would hold 24.7 % of it, and this one first reaches that after 2.0 crossings, four times later than sound passes the middle. Before that it even dips the wrong way. So the answer to "how much is the rod turning?" is settled at once, and the answer to "which part of it is?" takes a while.

## The far end joins in

After the push the far end is in no hurry to agree with the rest. With dashpots like the ones above, it would keep swinging for hundreds of crossings. So here is the same push with dashpots 100 times stronger, to see where it all ends:

![The far end's spin swings about, then settles at J·d / I](../figures/far_end_spin.png)

The far end first swings the wrong way, then overshoots to 1.8 times the final spin, and only then calms down. From 9.6 crossings on, it stays within 10 % of J·d / I, the spin of a rigid body given the same push. Once the wobble has died, it is 0.012 % away.

That is the claim of this project in one curve. Nobody told the rod to be rigid. Its springs and dashpots only act between neighbours, and turning as one is what is left when they have finished.

The dashed line is a prediction with no time steps in it. A small push splits into the rod's natural ways of wobbling, its *modes*; each one dies away at its own known rate, and adding them up again gives the far end's spin. The simulation stays on that line to about a millionth.

How long this takes is the dashpots' doing as much as the rod's: ten times weaker ones would need about 91 crossings. Where it ends doesn't depend on them at all. Dashpots this strong also pass the push along ahead of the sound wave, which is why the far end stirs so early here; the arrival above was timed without any.

## Most of the push becomes heat

Only 1.6 % of the push's energy ends up as sliding and turning. The other 98.4 % goes into wobble, and from there into heat in the dashpots. One particle out of 240 took the whole push, so it shot off far faster than the rod as a whole could ever go, and most of that speed had to be lost to its neighbours. The dashpots take nearly all the energy and none of the angular momentum: they pull along the line between two particles, just as the springs do.

## How it was made

All with J = 0.01 and k = 1, stepped every 0.05 units of time; one sound crossing is 37.2 of them.

- **The animation:** `sims/02_rod.py`, dashpots c = 0.5, about a minute and a half. It also makes one of [a push 100 times harder, at its true size](https://datslok.github.io/rotation/videos/rod_wave_true_scale.mp4).
- **The two waves and the arrival:** `sims/02_rod_waves.py` draws stretching and bending apart; `sims/02_rod_arrival.py` times the far corner (no dashpots) and the far half's share (c = 0.5).
- **The settling:** `sims/02_rod_settling.py`, c = 50, about 10 seconds. The far end is the last 5 columns, and its spin is the turn that fits their motion best.
