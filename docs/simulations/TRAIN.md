# Simulation 7: the train

Push the last wagon of a long train. The wagon at the front can't move yet, as the news of your push hasn't reached it. But the train's centre of mass can't wait: Newton's second law says it starts moving at once, however the train is built inside.

The centre has moved and the front hasn't. There is only one way to do both: the train gets shorter. This simulation measures how much shorter it has to get, on a row of particles joined by springs. Time is in units of √(m/k), lengths in spacings between the particles.

[![Newton's rigid train above a train of springs, squeezed behind the point the sound has reached; their centres are level](../figures/train_t0.9.png)](https://datslok.github.io/rotation/videos/train.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/train.mp4)

Both trains get the same steady push from behind. The upper one is Newton's rigid train, where every wagon knows at once. In the lower one the news travels at the speed of sound, and the dotted line shows how far it has got. The orange lines, the two centres of mass, stay level the whole way. One train glides there, the other bunches up to get there, and the centre doesn't care.

## The least squeeze

How much must it give? No knowledge of the springs is needed, only counting.

- Say no spring is squeezed by more than a fraction ε of its length.
- The front wagon hasn't moved. So the next one has moved at most ε, the one behind it at most 2ε, and a wagon at distance s from the front at most ε · s.
- On average a wagon sits half the train's length ℓ from the front. So the average wagon has moved at most ε · ℓ / 2.
- But the average wagon's motion *is* the centre's, and Newton has already decided that. Call it X.

So X is at most ε · ℓ / 2, and turned around:

```
ε ≥ 2X / ℓ
```

The news needs the time ℓ / v to reach the front, where v is the speed of sound. Call that one *crossing*. A steady push that gives the whole train the acceleration a has by then moved the centre X = ½ a (ℓ / v)², and the least squeeze becomes

```
ε ≥ aℓ / v²
```

A longer train must give more, and so must one pushed harder. A stiffer one, with faster sound, gets away with less.

![The squeeze against the train's length: the average spring on the predicted line, the worst one about 30 % above it](../figures/train_lengths.png)

The average spring lands on the line, within 0.3 % from 40 particles up. The most squeezed one is 27 to 35 % above it. That is the particles' doing: a row of separate particles can't carry a perfectly sharp front, so it rings a little behind it.

The lower line is this project's first version of the bound, half as strong. It was true, but it asked only that *some* wagon had moved as far as the centre, and not that the average one had.

## However you push

![The largest squeeze for four kinds of push, all above the minimum](../figures/train_pushes.png)

Could a cleverer push get below the minimum? Here are four, each measured against its own 2X / ℓ. None does. The sudden, steady push comes closest, and in a smooth elastic row it would sit exactly on the line: every part squeezed equally, nothing wasted.

A gentle push doesn't escape either. It has simply moved the centre less by the time the news arrives, so it has less to make up for, and its minimum is small.

## Let the news cheat

The whole argument rests on one assumption: the front can't know yet. So let it know.

![With stronger dashpots the far end moves early, and the largest squeeze drops far below the minimum](../figures/train_dashpots.png)

A dashpot, the damper along each spring, reacts at once to how fast its two ends approach each other. Strong ones therefore pass the push along ahead of the sound. With the strongest here, c = 50, the far end has already moved 93 % as far as the centre by the time the sound arrives, and the worst spring is squeezed by only 16 % of the "least" amount.

No law is broken. The dotted line is the same counting argument, with the far end's own head start taken off, and every run stays above it. What has gone is the speed limit, and the minimum went with it. **It is the speed limit that forces a body to give.**

## With the speed of light

In a simulation made of springs and dashpots, the speed limit can be cheated. In our universe there is one that can't: light's.

Take a rod one metre long and push one end so that it accelerates at 10 m/s², about as hard as gravity pulls. The limits below are for a sudden, steady push:

| The news travels at | Some part is squeezed by at least |
|---|---|
| the speed of sound in diamond, about 18 km/s | 3 parts in 100 million |
| the speed of light | 1 part in 10 million billion |

The second row holds for any material whatsoever, however stiff, as long as its mass is spread evenly, and to leading order for slow motion. It is derived, not simulated. It is absurdly small, but it isn't zero, and that is the point: nothing in our universe can be pushed from one end without giving a little.

**The number itself is well known.** With light, the squeeze is at least aℓ / c², and relativity has met aℓ / c² before:

- **The perfectly rigid rod.** It can speed up along its own length only while its front accelerates by less than c² / ℓ, which says that aℓ / c² is below 1. At that limit its rear end reaches the *Rindler horizon*, a distance c² / a behind the front, where it would need an infinite acceleration to keep up.
- **Medina (2006)** used the same crossing time as we do: a body stays nearly rigid only if its speed hardly changes while the news crosses it. That too gives an acceleration well below c² / ℓ, but no squeeze.

The rod's limit answers another question, though. It is a ceiling on the acceleration, and below it the rod isn't squeezed at all, because every part of it is pushed along in just the right way from the start. Our train is pushed from one end only, and its front has to wait for the news. That gives a floor under the squeeze, at any acceleration. A floor of this form was not found in the sources checked, but the argument is so short that it may well be in a book we haven't read ([PRIOR_WORK.md](../research/PRIOR_WORK.md), "The straight-line twin").

The train goes in a straight line because there the argument is strict. For a turning body the same idea holds only on average, and how little a wheel can bend is [a story of its own](WHEEL.md).

## How it was made

`sims/07_train.py`, about a minute and a half.

- **The train** is a straight row of unit masses, one spacing apart, so sound travels one spacing per unit of time. The push is tiny, a = 1e-8, and lands on the first particle.
- **The first two figures** have no dashpots, so the news keeps to the speed of sound, all but a faint whisper: the far end has moved 1 to 5 % of X when the sound arrives. Rows of 10 to 160 particles, and 40 for the four pushes.
- **The dashpot figure** uses 10 particles, so that strong dashpots reach the far end early, and time steps 25 times shorter, which strong dashpots need.
- **The numbers** are in `out/07_train/`. In every measured run the centre moved as Newton says, to 2 parts in a million.
- **The [video](https://datslok.github.io/rotation/videos/train.mp4)** has 30 wagons, the motion drawn 860 000 times larger. Each dashpot in it stays off until its spring is strained by half of aℓ / v². That threshold was picked by eye, so no number here comes from the animation.

The derivation, and what runs ahead of the sound: [MINIMUM_STRAIN.md](../research/MINIMUM_STRAIN.md), "Route A made sharp".
