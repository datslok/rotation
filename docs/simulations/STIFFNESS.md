# Simulation 3: the stiffness sweep

One unit of time is √(m/k) of the softest rod, k = 1 ([MEASURED.md](../MEASURED.md)).

Newton's rigid body starts turning the instant it is pushed. Real ones don't. So take simulation 2's rod, make its springs stiffer and stiffer, up to 10,000 times, and see where that leads.

![Stiffer rods feel the push sooner; calming down takes dashpots too](../figures/stiffness_times.png)

**The push arrives sooner** (green). Sound travels as the square root of the stiffness, so springs 100 times stiffer carry the push across in a tenth of the time. On these axes that is a straight line of slope −1, and the simulation gives −1.000.

**The far end joins in sooner too, if the dashpots keep up** (blue). When they grow with the square root of the stiffness, a stiffer rod is the same rod on a faster clock, so this slope has to be −1. Getting it checks the simulation more than it tests nature.

**If they don't keep up, stiffness hardly helps** (orange). A stiffer rod swings faster, but a dashpot only cares how fast its spring stretches, not how stiff it is. So each second it takes the same share of the wobble, however many swings that second holds. Stiff springs deliver the news; only dashpots make the far end settle down about it.

![However stiff, every rod ends at the same spin](../figures/stiffness_omega.png)

And every rod that was run until it settled ends at the same spin, J·d / I, to 0.055 %. The stiffness decides when, never whether, and never how much. So the end of the road, infinite stiffness, means "starts at once", and not "doesn't start".

Made by `sims/03_stiffness.py` in about two minutes: J = 0.01, dashpots c = 50√k or c = 50, and none for the arrival. The time step shrinks as 1 / √k. The orange line beyond its three squares is a prediction only, from the modes, as those runs would take too long. Its small steps are real: which swing is the last one outside the 10 % band changes with the stiffness.
