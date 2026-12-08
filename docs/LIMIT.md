# Newton's rigid body, and the one that never turns

A rigid body turns in Newton's world because its push is passed on along the lines between its parts. Share the same push evenly instead, and the body slides without turning. Both can be instant, so "instant" isn't what separates them.

The question is the user's (Dec 7 2026): why does Newton's limit keep angular momentum, when a push shared instantly between every particle doesn't? Everything here is derived, unless it names a source or a run.

## Why Newton's limit keeps angular momentum

Angular momentum L measures how much a body is turning about its centre of mass. A push of size J at a distance d from the centre puts in L = J·d.

A bond pulls its two particles with **f** and −**f**, equal and opposite. Their turning effects add up to

```
r₁ × f − r₂ × f = (r₁ − r₂) × f = 0
```

because **f** points along the line from one particle to the other, and a force along that line can't turn it. So the bonds can't change L. Only the push can, and it gives L = J·d.

The stiffness k appears nowhere in that. So L = J·d at k = 1, at k = 100, and at every k after that. **A limit inherits what is true at every step on the way,** so Newton's rigid body has L = J·d too.

What does depend on k is the delay, the time the push takes to cross the body. It falls as 1 / √k: never zero for any real springs, and as small as you like.

Rigid means the body can only slide and turn. With its momentum and its L both fixed, there is one motion left:

```
Δvᵢ = J / M + ω × (rᵢ − R),     ω = J·d / I
```

Every particle gets the slide J / M, plus a turn that depends on where it sits. For a thin rod pushed sideways at one end, that is 4J / M at the pushed end, J / M in the middle, and −2J / M at the far end. The far end kicks *backwards*.

## Why the even split loses it

The invented law, "fully rigid relativity" ([SHOWING.md](SHOWING.md)), gives every particle the slide J / M and nothing more. Then

```
L = Σ mᵢ (rᵢ − R) × J / M = [Σ mᵢ (rᵢ − R)] × J / M = 0
```

The bracket is zero because that is what "centre of mass" means: the offsets from it, weighted by mass, cancel. The momentum comes out right, and the angular momentum is gone.

Two unit masses a distance ℓ apart show where it went. Push the left one sideways:

| | Left gets | Right gets | Momentum | L |
|---|---|---|---|---|
| Newton's limit | J | 0 | J | J·ℓ / 2 = J·d |
| Even split | J / 2 | J / 2 | J | 0 |

The right mass gets nothing at first, as a bond can't push sideways. One mass moving and one at rest is already a slide plus a turn.

To get from the first row to the second, take J / 2 from the left mass and hand it to the right one. That is an equal and opposite pair, so momentum survives. But it points across the line between them, so it turns the pair, by ℓ · J / 2: exactly the L that went missing.

Newton's third law, in its strong form, has two halves. "Equal and opposite" protects momentum. "Along the line between them" protects angular momentum. The even split keeps the first half and drops the second.

## Is angular momentum assumed, or explained?

> Newton's rigid body doesn't create angular momentum, it *assumes* it is kept. The springs show how it gets around the body, and the symmetry of space says why it can't get lost.

**Nothing is created.** Whoever pushes the rod gets the opposite angular momentum, −J·d about the same point, so the total stays the same. Under the even split the pusher still gets −J·d, and the rod gets nothing: that is where the books don't balance.

**The rigid body can't say how.** The model has no parts pushing on each other, so it can't show how the far end gets its share. The rule τ = dL/dt is put in.

> Angular momentum isn't in Newton's three laws. It's in the *forces* nature happens to use, and the symmetry of space is why nature uses those.

**The three laws, as usually stated, don't give it.** Let two masses push each other sideways, equally and oppositely:

```
   ↑
   ●─────────●
             ↓
```

F = ma holds and momentum is kept, yet the pair spins itself up, faster and faster, with nobody touching it. One more fact rules it out: forces act along the line between the two masses. With it, conservation of L is a theorem, proved above.

**Why forces are like that takes two things together.**

- **Space has no preferred direction,** so turning a whole body changes nothing about its energy.
- **The force comes from an energy,** as a spring's comes from its length. Turning the body changes no lengths, so it costs no energy, so the springs have no torque to give.

The symmetry isn't enough alone: the sideways pair looks the same from every direction too. What it lacks is an energy. Each turn would hand out more work for free, so it would be a free energy machine, which is usually a sign that the universe is about to say no. That symmetries give conservation laws, for any system whose motion comes from such an energy function (a Lagrangian), is Emmy Noether's theorem of 1918. (The Noether of Herglotz–Noether is her brother Fritz.)

The chain ends there, as far as we know today: why space has no preferred direction, nobody can say.

**Who put it in.** Newton proved the case of one body pulled towards a fixed point: it sweeps out equal areas in equal times (*Principia*, Book I, Proposition 1). Euler used the general principle in 1744, and in 1775 made it a law of its own, beside Newton's.

*(Sources, read Dec 7 2026 as search summaries, not in full: [Balance of angular momentum](https://en.wikipedia.org/wiki/Balance_of_angular_momentum), which cites Truesdell for Euler; [a commentary quoting Truesdell](https://sites.uwm.edu/nosonovs/?p=371); Nauenberg on Proposition 1, [arXiv:math/0112048](https://arxiv.org/abs/math/0112048); [The Noether theorems in context](https://arxiv.org/abs/2004.09254).)*

## A limit, and exactly instant

It is tempting to say that Newton's body turns *because* it is only a limit, and that a truly instant one wouldn't. That isn't so:

| Body | Delay | The push is shared | Result |
|---|---|---|---|
| Real, made of springs | some | along the bonds | bends, then turns |
| Newton's, as a limit | towards 0 | along the bonds | turns, L = J·d |
| Exactly rigid | exactly 0 | along the lines between particles | turns, L = J·d |
| Exactly rigid, invented | exactly 0 | evenly | slides, L = 0 |

The third row decides it: it is truly instant, and it still turns. Forces along those lines keep momentum and L, and the one rigid motion with both is the turn above.

There is a real difference underneath, though. **"Exactly instant" doesn't say who gets what.** In a body of springs, the stretch decides the forces. In an exactly rigid one nothing stretches, so a rule for sharing the push has to be added. The limit brings its rule with it, from the bonds. The invented law brings another, and where that one comes from is [further down](#where-the-even-split-comes-from).

The limit also hides a moment. Ask how fast the far end of the thin rod moves at a time t after the push:

```
fix k, let t → 0:         0           the push hasn't got there yet
fix t > 0, let k → ∞:     −2J / M     already turning with the rest
```

However stiff the body, there is a moment when its far end hasn't noticed. Newton's rigid body skips it. *(The second line needs dashpots that grow with √k, as in the simulation below, so the wobble has died by any given t.)*

## Where Newton cheated, and where he didn't

Newton's mechanics is what relativity looks like when everything is slow compared with light. Seen from there, one of the rigid body's assumptions was a cheat, and it wasn't angular momentum:

| | Newton's world | Relativity |
|---|---|---|
| Angular momentum is conserved | yes | yes |
| Signals have a top speed | no | yes, c |
| Exactly rigid bodies | allowed | impossible |

With no top speed, a push may cross a body in no time, so a body can be rigid, keep L and turn. Nothing contradicts anything.

Put the speed limit back, and rigidity has to go. Push one end of a rod, and the far end can't know for at least its length / c. Until then one end moves and the other doesn't, so the rod deforms. L never enters that argument, so giving up L wouldn't save rigidity.

**In relativity, almost rigid and exactly rigid really do part ways.** A real body can be set turning, because it deforms a little. An exactly rigid one, in Born's sense, can't go from rest to turning at all (Herglotz and Noether, 1910, [PRIOR_WORK.md](research/PRIOR_WORK.md)). No limit joins them, as no body's stiffness can carry a signal past c ([RELATIVITY.md](research/RELATIVITY.md)). The theorem says the turn is impossible, not that the body slides and loses its L. That part takes one more demand, as follows.

Real matter falls short of rigid long before light matters. Sound crosses a metre of stainless steel, at 5.9 km/s ([SOUND_SPEED.md](research/SOUND_SPEED.md)), in about 0.17 milliseconds. Light needs 3.3 nanoseconds, some 50,000 times less. So the rigid body is first an approximation of matter, and relativity adds that no better matter could make it exact.

## Where the even split comes from

The invented law isn't an arbitrary one. It is forced, once you ask for three things together. (That the README should say so is the user's choice, Dec 8 2026.)

1. **Relativity, and a body that is exactly rigid,** in Born's sense: neighbouring bits keep their distance, as measured by someone moving along with them.
2. **The body starts at rest.** Then by Herglotz–Noether it can't start turning, so it can only slide. Ehrenfest's wheel shows why: the spinning rim would contract along its motion and the spokes wouldn't ([PRIOR_WORK.md](research/PRIOR_WORK.md)).
3. **Momentum is kept.** For a push that leaves the body slow next to light, sliding means one velocity V for every particle, so

```
Σ mᵢ V = J,     V = J / M
```

Every particle gets J / M per unit of mass, which is the even split *(derived here)*. Faster, or under a hard push, a rigid slide needs the back to accelerate a little more than the front, and the shares are no longer quite equal.

**Rigidity alone doesn't force it.** Without step 1's relativity, a rigid body may turn, and keeping L as well as momentum gives Newton's motion instead.

**The result breaks what it was built from.** Every particle gets its share at once, so the news outruns light. And relativity keeps angular momentum, where the even split loses J·d. Ask for that as well, and no motion is left: the body may not turn, and must. So the law doesn't describe a possible universe. It shows what asking for perfect rigidity costs, and why nothing has it.

**The sideways dampers are not forced by anything.** They are an experiment, to see whether the forces' direction matters when nothing is instant ([WRONG_FORCE.md](simulations/WRONG_FORCE.md)).

In short: Newton's rigid body turns because his world has no speed limit. Ours has one, so nothing is exactly rigid, and real things turn by deforming a little. The rigid body is what that looks like when the deformation is too small and too quick to notice.

## The simulation

[![Springs, stiffer springs, Newton's rigid body and the even split, at t = 150](figures/stiffer_to_newton_t150.png)](https://datslok.github.io/rotation/videos/stiffer_to_newton.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/stiffer_to_newton.mp4)

`sims/06_stiffer_to_newton.py` gives the same small push to four bodies: simulation 2's rod, the same rod with springs 100 times stiffer, Newton's rigid body (from its formula), and the invented even split. Time is in units of √(m/k) of the softer rod; the motion is drawn 100 times larger.

Prediction: for a small push, x(k, t) = J / √(km) · f(√(k/m) t). In words, a body 100 times stiffer does the same bending, 10 times smaller and 10 times sooner, if its dashpots grow with √k.

| | Predicted | Measured |
|---|---|---|
| L, both rods | J·d = −0.1975 | −0.1975 |
| Bend of the soft rod at 10t over the stiff one's at t | 10 | 9.996 to 10.010 |
| L, the even split | 0 | 0 |

The minus sign says clockwise. The stiff rod is still wobbling at the end of the run, as the slowest wobble takes far longer to die than to swing. What has become small is the size of the wobble, not its speed.
