# Simulation 7: the least a body must bend

Put your hands on the edge of a merry-go-round and push. Your hands only touch the rim, yet the middle starts turning too. Something has to drag it along, and that something is the material in between, pulled out of shape. No bending, no turning.

So how little bending can you get away with? This simulation measures it, on a wheel made of 931 particles, pushed evenly all round its rim. Time is in units of √(m/k), lengths in lattice spacings.

[![Two wheels half a crossing after the push began: one has a turning rim and a middle still at rest](../figures/two_wheels_t0.5.png)](https://datslok.github.io/rotation/videos/two_wheels.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/two_wheels.mp4)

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

The grey line is this project's first guess for the minimum, αR² / 2v² with the fastest sound. It rests on a good argument: the far side can't move before the news has reached it. But for a turning body it holds only on average, not for the worst spring, and it has little to say about a gentle push. A gentle push slips under the line, and with weak dashpots even a sudden one does, so for the wheel it is no minimum. Along a straight line the argument is strict, and [the train](TRAIN.md) puts it to the test.

## Small wheels cheat a little

![The largest stretch against the wheel's size](../figures/wheel_sizes.png)

A wheel of radius 5 bends only two thirds as much as the formula says it must. It isn't breaking any law; it just isn't a smooth disc. Probably its outermost springs sit well inside the rim, where there is less to drag. Large wheels come out a little above the line instead, as their jagged rims concentrate the strain. So from radius 5 to 16 the largest stretch grows as R to the power 2.38, not 2.

The dotted line is each wheel's own exact solution, worked out without any time steps. There the simulation agrees to 0.12 % or better.

## Push too hard, and it breaks

Real materials only bear so much bending. So let a spring snap for good once it is stretched by more than 0.1 %, and push the rim harder and harder until one does.

[![Two wheels after 4 crossings: the one pushed 10 % less hard is whole, the other has cracks running inwards](../figures/breaking_t4.0.png)](https://datslok.github.io/rotation/videos/breaking.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/breaking.mp4)

The right wheel is held at exactly the push that snapped its first spring. That one snap is enough to doom it. The neighbours have to carry what the lost spring carried, so they snap too, and cracks run inwards until the rim is in shreds around a mostly whole core. The left wheel gets 10 % less push, and the bending doesn't break it.

How hard is too hard? Turn the bending formula around, and it gives a fastest spin-up:

```
α_max = 8v² / R² × 0.1 %
```

![The spin-up at which the first spring snaps, against the wheel's size](../figures/fastest_spin_up.png)

A wheel twice as big must be spun up about four times as gently. The wheel of radius 16 snaps 4.7 % below the smooth disc's formula, and within 0.3 % of its own exact solution. The smallest one holds out to 52 % above the formula, for the same reason that it bends less.

The left wheel isn't safe for ever, though. It keeps spinning faster, and spinning stretches springs too, just as you feel pulled outwards on a merry-go-round. At 7.8 crossings, a little after the animation ends, it snaps as well. So the limit on α is only clean for a push that gets there quickly, but not too quickly:

| The push reaches the limit after | α at the first snap, against bending alone |
|---|---|
| 0.3 crossings | 17 % above: the bend lags behind the push |
| 1 | the same, to 0.1 % |
| 3 (used above) | 0.3 % above |
| 10 | 5 % below: the spinning helps to snap it |

## How to turn a wheel without bending it

There is a loophole. Push every particle, not only the rim, each in proportion to its distance from the centre. Then nobody has to drag anybody, and the wheel turns with no strain from the spin-up at all. But hands can't reach inside a wheel. Any push through the surface pays the price.

## How it was made

`sims/07_wheel_strain.py`, about two minutes, and `sims/07_breaking.py` for the breaking wheel, a little over two.

- **The push** is the same force on every rim particle, always along the rim. It grows smoothly to full strength and then stays. It is tiny, α = 1e-10, so that the stretch a wheel gets from spinning stays out of the numbers.
- **The figures:** weak dashpots, c = 0.5, and none for the orange line. Each run is followed for 3 crossings after the push has reached full strength. The numbers are in `out/07_wheel_strain/`.
- **How bent** a particle's surroundings are is the shear strain its own springs give. The last two figures take the single most stretched spring.
- **The [first video](https://datslok.github.io/rotation/videos/two_wheels.mp4):** the motion is drawn 30 million times larger. Its dashpots switch on once their spring is strained by 5 % of ⅓ αR², a threshold picked by eye, so nothing is measured from it.
- **The [breaking wheel](https://datslok.github.io/rotation/videos/breaking.mp4)** has weak dashpots. The wheels really turn by only about 7 degrees, as 0.1 % is so little stretch, so the turn is drawn 20 times larger; cracks and gaps are true. Only the first snap is a measurement. The rest is for watching: the cracks follow the lattice's rows, their number changes by a few per cent with the time step, and loose pieces can drift through each other. Through all of it the wheel has exactly the angular momentum the push gave.

Why a push through the surface must bend a body, derived three ways: [MINIMUM_STRAIN.md](../research/MINIMUM_STRAIN.md).
