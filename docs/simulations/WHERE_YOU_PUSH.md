# Simulation 4: where you push

Lay a pencil on the table and flick it. Flick the tip and it spins; flick the middle and it only slides away. How much a body turns depends on where it is pushed, and this simulation measures how.

It is simulation 2's rod and simulation 2's push, straight up on the bottom edge, at six places from one end to the other. Time is in units of √(m/k), lengths in lattice spacings.

![The final spin against where the push lands: a straight line through zero](../figures/where_you_push.png)

## Twice as far out, twice the spin

A push J that lands a distance d from the centre of mass puts in angular momentum J·d, all of it at once. The springs can move it around inside the rod but never change it. So when the rod finally turns as one, with moment of inertia I, its spin has to be J·d / I: a straight line through zero.

The two ends are read separately, each from its 5 outermost columns, because the question is whether the rod turns *as one*. It does. Both ends land on the line for every push, at most 0.0056 spacings of lever arm off it, where the longest arm is 19.75.

What is left is the last trace of the bending, which turns the two ends opposite ways. It would go on shrinking if the runs went on.

## Through the centre

[![Three rods, pushed at the end, halfway out and through the centre](../figures/three_places_t150.png)](https://datslok.github.io/rotation/videos/three_places.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/three_places.mp4)

The rod pushed through its centre gets just as hard a push as the others. It bends like a bow, as its middle leaves before its ends have heard about it. But the bend is the same on both sides, the two ends' turning cancels, and the rod slides off without turning.

No particle sits under the centre, because every other row of the lattice is shifted half a spacing. So that push is shared by the two nearest particles: ¾ on the one a quarter of a spacing to the right, ¼ on the one three quarters to the left. Their turning effects cancel exactly, as on a seesaw with the heavier child sitting closer in.

## The slide doesn't care

All six rods slide off at the same speed, J / M, with M the whole rod's mass. It is tempting to think a push at the end is partly "used up" on turning, so that less is left for sliding. It isn't. Momentum and angular momentum are separate accounts, and the push pays into both.

Then where does the energy for the turning come from? From what would have become heat. One particle takes the push and shoots off with the same energy wherever it sits, and most of that is lost in the dashpots. For a particle near the centre, 0.4 % of it is left as sliding, and nearly all the rest is lost. At the end, 1.6 % is left, as sliding and turning together (both from the formulas J² / 2M and (J·d)² / 2I; simulation 2 also measured the 1.6 %).

## How it was made

`sims/04_where_you_push.py`, about a minute and a half. J = 0.01 and k = 1 throughout, stepped every 0.05 units of time.

- **The figure:** dashpots c = 50, each run until it has settled, at t = 864 to 1032. The numbers are in `out/04_where_you_push/where_you_push.csv`.
- **The animation:** dashpots c = 0.5, so the bending shows, with the motion drawn 100 times larger.
