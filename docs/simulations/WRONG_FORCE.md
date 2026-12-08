# Simulation 6: the wrong force law

Why can things turn at all? Because the forces inside them point the right way: along the line between two particles. This simulation breaks that rule, twice, and both times the turning disappears.

Time is in units of √(m/k).

## First try: share the push evenly

Invent a law: push one corner of the rod, and every particle gets an equal share of the push at once. The rod slides off and never turns. Its momentum is right, and the angular momentum the push should have given it is missing. The law is less arbitrary than it looks: it is what relativity and perfect rigidity leave you with ([LIMIT.md](../LIMIT.md#where-the-even-split-comes-from)).

`sims/06_wrong_force.py` draws this beside the real rod and Newton's rigid body, as three universes given the same push.

▶ [Watch the three universes](https://datslok.github.io/rotation/videos/three_universes.mp4)

But that law breaks two rules at once. It ignores the direction between particles, and it is instant. So which of the two stops the turning?

## Second try: change only the direction

Think of two people holding the ends of a rope and circling each other. The rope can only pull them together, so it can't stop them circling. Now put something between them that resists the circling itself. They slow down and stop, though nobody outside has touched them.

That is the second invented law. Take the real rod, with all its springs and dashpots, and give every bond one more damper: one that brakes *sideways* motion between its two particles. Nothing is instant now. The dampers only act between neighbours, just as the dashpots do, and their two forces are still equal and opposite. They just point across the bond instead of along it.

[![The real rod has turned a long way; the other one has stopped turning](../figures/giving_up_t1100.png)](https://datslok.github.io/rotation/videos/giving_up.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/giving_up.mp4)

Both rods got the same push on the lower left corner. The real one bends, turns and keeps turning. The other one starts to turn, and then gives up. It still slides as fast as the first: its momentum is all there.

![Angular momentum: kept with real forces, dying with sideways dampers](../figures/sideways_L.png)

Its angular momentum has simply gone, all but 1.4 % of it. Nobody took it. So speed was never the point: **it is the direction of the forces inside a body that lets it turn.**

## How fast it dies

When the rod turns as one, at spin ω, the two ends of each bond pass each other sideways at ω times its length. So each of the 629 bonds brakes the rod equally, and the spin should die away evenly, falling to about a third (1/e) every I / (629 × 0.2) = 259 units of time. This is the dotted line.

It is an estimate, as the rod isn't turning as one: it has only just been pushed, and it is still bending. At worst, 12 units of time after the push, it is off by 5.4 % of the push's angular momentum. From 200 on it is within 0.8 %.

## Doesn't real friction act sideways?

It does. Rub two balls against each other and the friction points across the line between them. But real balls can spin, and the turning that friction takes from their circling goes into that spin. Nothing is lost. Our particles are points and can't spin, so here it has nowhere to go.

## How it was made

`sims/06_sideways.py`, just under two minutes: J = 0.01, ordinary dashpots c = 0.5, sideways dampers of strength 0.2, the motion drawn 100 times larger. The strength was picked so that the rod can be seen to start turning before it stops; a stronger one stops it sooner. The numbers are in `out/06_sideways/sideways.csv`.

Why Newton's rigid body keeps its angular momentum, and whether that is assumed or explained: [LIMIT.md](../LIMIT.md).
