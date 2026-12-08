# Simulation 1: the dumbbell

One unit of time is √(m/k) ([MEASURED.md](../MEASURED.md)).

The simplest body that can turn: two masses joined by one spring. Push one of them sideways, sharply, and watch what the other one knows.

## Angular momentum goes in at the instant of the push

Angular momentum L measures how much a body is turning about its centre of mass: each mass's distance from it, times its speed across that line, added up. A push of size J at a distance d from the centre puts in exactly L = J·d, at the instant it lands. The spring can't change that afterwards: it pulls the two masses towards each other along the line between them, equally and oppositely, so its two turning effects cancel. It can only move L around inside the body.

![L steps up at the push and stays](../figures/dumbbell_L.png)

The simulation's L steps from 0 to J·d at the push, and stays there to 1.6e-14 of itself, which is rounding.

## The far mass feels nothing at first

At the instant of the push, the spring lies along the rod at its rest length, so it pulls on neither mass. The far mass gets no force at all, and certainly not a sideways one. Then the pushed mass moves off at speed J (its mass is 1), and the spring does two things at once: it tilts, by an angle of about Jt/ℓ after a time t, and it stretches, by about J²t² / 2ℓ, with ℓ the spring's length. The spring pulls only along itself, so the far mass is pulled along the rod by k J²t² / 2ℓ, and sideways only through the tilt: k J³t³ / 2ℓ².

![The far mass's force grows as t² along the rod and t³ sideways](../figures/dumbbell_far_force.png)

On log-log axes those are straight lines of slope 2 and 3. The simulation follows them to every digit printed 0.01 after the push, is 0.8 % below at 0.1, and drifts off by 1, as the bond has swung by then and the small-angle picture no longer holds.

## The spin is there at once

The surprise: the dumbbell's spin ω, how fast it turns, is J·d / I the instant the push lands, where I, the moment of inertia, adds up each mass times its distance from the centre squared. The centre of mass jumps to half the pushed mass's speed, since it is the average of the two masses. Seen from the centre, the pushed mass moves one way at J/2 and the far mass the other way at J/2, across the rod: that is already a turn at J·d / I. The far mass, still at rest, is already turning, about a centre of mass that has walked off without it.

Nothing lies between the two masses, so nothing has to travel before the body turns. Where the turning has to cross the body as a wave, and takes its time, is simulation 2, the rod.

## What wobbles is the spring breathing

![ω starts at J·d / I, breathes, and settles 0.98 % below it](../figures/dumbbell_omega.png)

The masses start moving straight, across the rod, but staying on a circle needs a pull towards the centre. So they fly outward until the spring has stretched enough to supply it: k (ℓ − ℓ₀) = μ ω² ℓ, where ℓ₀ is the rest length and μ, the reduced mass, is ½ for two unit masses. They overshoot, and the spring breathes in and out, while the dashpot inside it slowly takes the breathing away.

L can't change, so the spin follows the length: ω = L / I, and a longer dumbbell has a larger I. The spin dips as the dumbbell stretches, swings back as it shortens, and settles where the stretch holds steady, **0.98 % below the brief's J·d / I** for this push. The brief's formula uses the shape at rest; a spinning body of springs has to be stretched, by an amount that grows as ω². So J·d / I is the limit of gentle pushes or stiff springs, and the settled ω matches the stretched shape's L / I to 2.7e-6.

## How it was made

`sims/01_dumbbell.py`: two unit masses one unit apart, one spring of stiffness k = 1 with a dashpot of strength c = 0.1 along it, stepped every 0.01 units of time with velocity Verlet ([THEORY.md](../THEORY.md)). The dumbbell rests until t = 2, then the right mass gets J = 0.1 straight up. The run stops once the breathing's energy has stayed below 10⁻⁹ of the energy the push put in for half a breathing period, here at t = 76.45, about 2 seconds of computing. Every step's numbers are in `out/01_dumbbell/dumbbell.csv`; the predictions against the results are in [MEASURED.md](../MEASURED.md).
