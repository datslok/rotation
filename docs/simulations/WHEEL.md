# Simulation 7: the least a body must bend

Put your hands on the edge of a merry-go-round and push. Your hands only touch the rim, yet the middle starts turning too. Something has to drag it along, and that something is the material in between, pulled out of shape. No bending, no turning.

So how little bending can you get away with? This simulation measures it, on a wheel made of 931 particles, pushed evenly all round its rim. Time is in units of √(m/k), lengths in lattice spacings.

![Two wheels half a crossing after the push began: one has a turning rim and a middle still at rest](../figures/two_wheels_t0.5.png)

The orange spokes start out straight. On the left, the push came suddenly: the rim is already turning, and the middle hasn't heard about it yet. The news travels inwards as a shear wave, the sideways kind, and needs 26 units of time to get from the rim to the centre. Call that one *crossing*.

## Every ring drags what is inside it

![How bent the wheel is at each distance from the centre, on the predicted curve](../figures/bend_inside.png)

Think of the wheel as rings. Each ring has to turn everything inside it, so the further out it sits, the more it has to drag. It also has a longer lever arm and more springs to share the work, and when all of that is put together, the bend at distance r grows as r²:

```
bend = α r² / 8v²
```

Here α is how quickly the spin grows, and v is the speed of the shear wave. In this lattice the right-hand side is ⅓ αr². Spin the wheel up twice as quickly and it bends twice as much; make the material stiffer, so that waves run faster, and it bends less.

The formula is for a smooth disc, and the wheel follows it: fitted between 0.3 and 0.8 of the radius, the ⅛ comes out as 0.1257, and the power of r as 1.991. Only the jagged rim scatters, where particles lack some of their neighbours.

## Gentle and sudden

![The largest stretch against how long the push takes to grow](../figures/gentle_and_sudden.png)

A push that grows slowly bends the wheel least, and dashpots make no difference to it. A sudden one bends it more, and here dashpots do matter: 25 % above ⅓ αR² with weak ones, 69 % with none. Without them the worst moment comes after 2 crossings, about when the wave has run in to the centre and back out to the rim. The wheel is hit by its own echo.

The grey line is this project's first guess for the minimum, αR² / 2v² with the fastest sound. It rests on a good argument: the far side can't move before the news has reached it. But that argument only bites when the push is sudden. A gentle push slips under the line, so for the wheel it is no minimum.

## Small wheels cheat a little

![The largest stretch against the wheel's size](../figures/wheel_sizes.png)

A wheel of radius 5 bends only two thirds as much as the formula says it must. It isn't breaking any law; it just isn't a smooth disc. Probably its outermost springs sit well inside the rim, where there is less to drag. Large wheels come out a little above the line instead, as their jagged rims concentrate the strain. So from radius 5 to 16 the largest stretch grows as R to the power 2.38, not 2.

The dotted line is each wheel's own exact solution, worked out without any time steps. There the simulation agrees to 0.12 % or better.

## How to turn a wheel without bending it

There is a loophole. Push every particle, not only the rim, each in proportion to its distance from the centre. Then nobody has to drag anybody, and the wheel turns with no strain from the spin-up at all. But hands can't reach inside a wheel. Any push through the surface pays the price.

## How it was made

`sims/07_wheel_strain.py`, about two minutes.

- **The push** is the same force on every rim particle, always along the rim. It grows smoothly to full strength and then stays. It is tiny, α = 1e-10, so that the stretch a wheel gets from spinning stays out of the numbers.
- **The figures:** weak dashpots, c = 0.5, and none for the orange line. Each run is followed for 3 crossings after the push has reached full strength. The numbers are in `out/07_wheel_strain/`.
- **How bent** a particle's surroundings are is the shear strain its own springs give. The last two figures take the single most stretched spring.
- **The animation** is `out/07_wheel_strain/two_wheels.mp4`, the motion drawn 30 million times larger. Its dashpots switch on once their spring is strained by 5 % of ⅓ αR², a threshold picked by eye, so nothing is measured from it.

Why a push through the surface must bend a body, derived three ways: [MINIMUM_STRAIN.md](../research/MINIMUM_STRAIN.md).
