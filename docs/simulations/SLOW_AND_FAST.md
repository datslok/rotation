# Simulation 5: slow and fast forces

Lean on a heavy door and it swings open. Hit it with a hammer and it shudders first. Textbooks use one equation for both, τ = Iα: the push's turning effect, the torque τ, sets how quickly the spin grows, α, and the moment of inertia I says how hard the body is to set turning. This simulation asks when a body made of springs really obeys it.

It is simulation 2's rod, pushed on the same corner with the same total push each time. Only how long the push takes is different. The natural unit for that is a *bend*, the time the rod's slowest bending wobble needs for one full swing. That is 321 of the usual units of time, √(m/k).

## The slower the push, the closer the rod follows

![Three pushes: the quicker, the further the far end strays from τ = Iα](../figures/torque_spins.png)

The orange line is the spin τ = Iα gives. The blue one is how fast the rod's far end really turns.

A quick push is over before the far end has joined in. It even turns the wrong way first, then overshoots. A push that takes 10 bends is another story: the far end is never more than 0.37 % away. The rod still bends while it is pushed, but by now the bend changes so slowly that it hardly adds to the turning.

[![The same push all at once, and spread over 3 bends](../figures/two_pushes_t480.png)](https://datslok.github.io/rotation/videos/two_pushes.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/two_pushes.mp4)

The same thing in pictures, with weak dashpots, so the bending shows. Both rods get the same total push. The left one is hit; the right one is pushed gently, and turns almost like a solid stick.

## "Slow" means changing slowly

![The error of τ = Iα against how long the push lasts](../figures/torque_error.png)

The error here is the largest gap, at any moment, between the far end's spin and the one τ = Iα gives.

**A smooth push** (blue), one that swells and fades, gets better fast: 10 times slower, 100 times more accurate. The bend follows the force, so what disturbs the turning is how quickly the bend *changes*. Spread the same push over 10 times the time, and the force is 10 times weaker and also changes 10 times more slowly.

**A push switched on and off** (orange) gets only 10 times better. It may last for ever, but it starts in an instant, and that is a jolt. A longer push is a weaker one, so the jolt shrinks, but it never goes away.

So a long push isn't the same as a slow one. What τ = Iα asks for is a force that changes slowly next to the body's own wobbling.

For pushes shorter than about 2 bends, it is the other way round, and the switched one does better. The smooth push squeezes most of its force into the middle of its time, so when both are quick it is really the more sudden one (a reading, not checked).

## Why nobody notices

Real things are stiff and their bends are short, so an ordinary push is many bends long. That is why τ = Iα looks like a law about rigid bodies. It is what a body that isn't rigid does when it is given time.

One equation holds at every moment, however hard the push: the torque is exactly how fast the rod's angular momentum L grows. The bonds can't change L. What takes time is for the whole rod to turn at the spin that goes with it.

## How it was made

`sims/05_slow_and_fast.py`, just over three minutes, most of it the longest pushes. The push, the springs and the time step are simulation 2's (J = 0.01, k = 1, 0.05).

- **The figures:** dashpots c = 50, pushes of 0.1 to 10 bends, each followed for one bend more. The far end and its spin are measured as in [simulation 2](ROD.md). The numbers are in `out/05_slow_and_fast/`.
- **The predictions** come from the rod's modes, its natural ways of wobbling, with no time steps. Beyond 10 bends the lines are prediction only, as those runs would take too long.
- **What τ = Iα gives** is the torque added up so far, over I. The torque is taken where the corner is at each moment: on the longest push the rod turns by about half a degree while it is being pushed, enough to blur an error this small.
- **The animation:** dashpots c = 0.5, the slow push lasting 3 bends, the motion drawn 100 times larger.
