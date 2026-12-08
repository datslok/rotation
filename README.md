# Rotation from deformation

Push one end of a stick and the whole stick turns. It looks as if the far end knows at once. It doesn't.

[![The wave crossing the rod](docs/figures/rod_wave_magnified.gif)](docs/videos/rod_wave_magnified.mp4)

▶ [Watch it larger, as a video](docs/videos/rod_wave_magnified.mp4)

The push goes in at the lower left corner. Each bit of the stick pushes and pulls on the bits beside it, and that is how the news travels: as a deformation, at about the speed of sound in the material. Until it arrives, the far end just lies there, because as far as it knows, nothing has happened.

So a stick can't just start to turn. It has to bend first. You never see it, because the bend is tiny and the news is quick: sound crosses a metre of steel in about a sixth of a millisecond. Here the motion is drawn 100 times larger than it is.

**Turning as one solid piece is what's left when the bending has settled.** The equations of rotation in the textbooks aren't wrong. They describe how the story ends, and skip the part where it happens.

This project simulates that part. Its bodies are made of particles joined by springs, with a small damper along each spring, a *dashpot*, like the one that stops a door from slamming. A spring knows only the two particles it joins. Nothing in it says "turn".

In the pictures, red springs are stretched and blue ones squeezed. In the graphs, what the theory predicts is dashed or dotted and what the simulation gave is solid, even where they disagree. A ▶ means there is a video to watch.

## What does the other end feel?

Start with the simplest thing that can turn: two balls joined by a spring. Push one of them sideways. What does the other one feel?

At first, nothing at all. A spring can only push or pull along its own length, and this push went across it.

And still, the pair is already turning. One ball moves and the other doesn't, and seen from the point halfway between them, that *is* turning:

```
 what happens          seen from the middle

 ↑                     ↑
 ●───────●             ●───────●
                               ↓
```

How much turning a push brings is called its *angular momentum*: the size of the push, J, times its distance from the centre, d. All of it is there from the first instant, and the spring can't change it, since pulling two balls straight towards each other doesn't turn them.

So the spring doesn't make the turning. The push brings it, and the spring only passes it around.

**The full story:** [docs/simulations/DUMBBELL.md](docs/simulations/DUMBBELL.md), with why the pair ends up turning 1 % slower than a solid one would.

## And when there is something in between?

The rod at the top is 240 particles, 40 along and 6 across. Now there is a whole crowd for the news to get through.

Two waves set off from the push. The quick one is a faint ripple of stretching and squeezing, and it travels about as fast as sound. Behind it comes a much bigger one: a bend. The far end hears about the push from the first, but it is the bend that brings the turning.

Then the far end overdoes it. Here are its first moments, with strong dashpots so that it calms down quickly:

![The far end's spin, settling](docs/figures/far_end_spin.png)

It swings the wrong way, then nearly twice too fast, and then it settles, almost exactly at the spin the textbook gives a rigid rod: J·d / I. (I, the *moment of inertia*, says how hard a body is to set turning.) Nobody told the rod to be rigid. Every particle only ever dealt with its neighbours, and this is what they ended up agreeing on.

It's an expensive agreement, though. Only 1.6 % of the push's energy ends up as motion of the whole rod, sliding and turning. The rest becomes wobble, and then heat.

**The full story:** [docs/simulations/ROD.md](docs/simulations/ROD.md), with how late the turning is, and where all that energy went.

## Simulation 3: the stiffness sweep

The same rod and push, on springs up to 10,000 times stiffer.

![Stiffer rods feel the push sooner; calming down takes dashpots too](docs/figures/stiffness_times.png)

The push reaches the far end sooner, exactly in step with the speed of sound (green). The far end also calms down sooner, as long as the dashpots grow with the springs (blue); if they don't, stiffness hardly helps (orange).

Where it ends never changes: all seven rods run to the end settled at J·d / I, to 0.055 %. Stiffness decides when a body turns, never whether.

**The full story:** [docs/simulations/STIFFNESS.md](docs/simulations/STIFFNESS.md), with the final spins, and why the orange line is nearly flat.

## Simulation 4: where you push

Flick a pencil at its tip and it spins; flick it in the middle and it only slides. The same rod and push again, at six places along the rod.

![The final spin against the lever arm](docs/figures/where_you_push.png)

The spin follows J·d / I at both ends of the rod, a straight line through zero: twice as far from the centre, twice the spin. Pushed through the centre, the rod bends like a bow and slides off without turning.

The slide is equally fast every time. A push at the end doesn't spend any of it on turning; it just leaves less for heat.

[![The nearer the centre the push lands, the less the rod turns](docs/figures/three_places_t150.png)](docs/videos/three_places.mp4)

▶ [Watch the video](docs/videos/three_places.mp4)

**The full story:** [docs/simulations/WHERE_YOU_PUSH.md](docs/simulations/WHERE_YOU_PUSH.md), with where the energy for the turning comes from.

## Simulation 5: slow and fast forces

Push a door gently and it swings; hit it with a hammer and it shudders first. The same rod and the same total push, given quickly or slowly.

![The far end's spin against what τ = Iα gives, for a fast, a medium and a slow push](docs/figures/torque_spins.png)

τ = Iα, the textbook rule for how a push changes a body's spin, is badly wrong about the far end when the push is quick. Spread the push over ten of the rod's own bending swings, and the far end follows the rule to 0.37 %.

But lasting long isn't enough. A smooth push given 10 times more slowly is followed 100 times better; one switched on and off only 10 times better, because it still starts with a jolt. What the rule needs is a force that *changes* slowly.

[![The same push all at once, and spread over 3 bends](docs/figures/two_pushes_t480.png)](docs/videos/two_pushes.mp4)

▶ [Watch the video](docs/videos/two_pushes.mp4)

**The full story:** [docs/simulations/SLOW_AND_FAST.md](docs/simulations/SLOW_AND_FAST.md), with both kinds of push, and why nobody notices.

## Simulation 6: the wrong force law

What lets a thing turn? Here is the real rod beside one with a single thing changed: an invented damper on every bond, whose forces point sideways, across the bond.

[![Two rods after the same push: only the one with real forces is still turning](docs/figures/giving_up_t1100.png)](docs/videos/giving_up.mp4)

▶ [Watch the video](docs/videos/giving_up.mp4)

Same push, same springs, nothing instant. The real rod keeps turning. The other one starts to, and then gives up, with nobody touching it. It still slides just as fast, but its angular momentum has vanished.

So what lets a body turn is the direction of the forces inside it, not their speed.

**The full story:** [docs/simulations/WRONG_FORCE.md](docs/simulations/WRONG_FORCE.md), with the first invented law, how fast the turning dies, and what real friction does instead.

## Simulation 7: the least a body must bend

You spin up a merry-go-round by its edge, and its middle comes along. The material in between has to drag it along, and it can only do that by bending. How little bending can you get away with?

[![A suddenly pushed wheel beside a gently pushed one](docs/figures/two_wheels_t0.5.png)](docs/videos/two_wheels.mp4)

▶ [Watch the video](docs/videos/two_wheels.mp4)

The left wheel was pushed suddenly. Its rim is turning already, and its spokes, straight a moment ago, show that the middle still knows nothing of it.

![The bend inside the wheel, growing as r²](docs/figures/bend_inside.png)

Each ring of the wheel drags along everything inside it, so the rim bends most: by αr² / 8v² at distance r, where α is how quickly the spin grows and v the speed of the sideways wave. A gentle push needs just that much. A sudden one bends the wheel more.

[![A whole wheel beside a cracked one](docs/figures/breaking_t4.0.png)](docs/videos/breaking.mp4)

▶ [Watch the video](docs/videos/breaking.mp4)

And if springs snap when stretched too far, every wheel has a fastest spin-up. The right wheel is held at the push that snapped its first spring, and it tears itself apart. The left one gets 10 % less, and the bending doesn't break it.

**The full story:** [docs/simulations/WHEEL.md](docs/simulations/WHEEL.md), with gentle and sudden pushes, small wheels that cheat, how hard is too hard, and how to turn a wheel without bending it.

### Why anything has to give at all

Push the last wagon of a long train. The front wagon can't move before the news reaches it, at the speed of sound. But the train's centre of mass starts moving at once, as Newton's second law says it must. So the train has to get shorter.

[![Newton's rigid train above a train of springs, squeezed, their centres level](docs/figures/train_t0.9.png)](docs/videos/train.mp4)

▶ [Watch the video](docs/videos/train.mp4)

For a steady push, some spring must be squeezed by at least aℓ / v²: a is the train's acceleration, ℓ its length and v the speed of sound. The average spring lands on that line, to 0.3 % for trains of 40 particles or more.

Let the news outrun the sound, through strong dashpots, and the squeeze drops to 16 % of that. It is the speed limit that forces a body to give.

**The full story:** [docs/simulations/TRAIN.md](docs/simulations/TRAIN.md), with the argument step by step, four ways to push, and what the speed of light demands.

## Stiffer and stiffer, towards Newton

Newton's rigid body turns the instant it is pushed. Is that because the push reaches every part at once? No: a push can reach every part at once and turn nothing. What matters is how it is shared.

[![Springs, stiffer springs, Newton's rigid body and the even split, at t = 150](docs/figures/stiffer_to_newton_t150.png)](docs/videos/stiffer_to_newton.mp4)

▶ [Watch the video](docs/videos/stiffer_to_newton.mp4)

The same push, up on the lower left corner, on four bodies. The first two are simulated rods, the second with springs 100 times stiffer: it does the same bending, ten times smaller and ten times sooner. The third is where they are heading, Newton's rigid body, drawn from its formula. All three have the push's angular momentum, J·d, because springs pull only along the line between two particles, and that can't change it, however stiff they are.

The fourth follows an invented law: every particle gets an equal share of the push. It is as rigid and as instant as Newton's, and it only slides. Stiffer springs never lead there. So where does it come from? That is the next question.

Made by `sims/06_stiffer_to_newton.py`, in about a minute and a half. The motion is drawn 100 times larger, and time is in units of √(m/k) of the softer rod.

## So what if something were perfectly rigid?

The fourth body isn't there to look silly. It is what you get if you take "perfectly rigid" seriously in a universe with a speed limit.

Being rigid isn't enough to stop a thing from turning. Newton's body is perfectly rigid, and it turns. But his universe has no speed limit, so the far end may hear about a push at once. Ours has one, the speed of light, and relativity comes with it. So let's ask for both: relativity, and a body where nothing ever stretches or gets squeezed.

**It can't start turning.** Think of a wheel. Once it spins, its rim is moving along its own length, and relativity makes moving things shorter in the direction they move. The spokes move sideways, so they keep their length. Now the rim is too short to reach around its own spokes. Something has to stretch, and we have just forbidden that. Paul Ehrenfest saw the problem in 1909, and a year later Gustav Herglotz and Fritz Noether proved it: a perfectly rigid body at rest can never start to turn.

**So it can only slide,** with every particle going equally fast. (For a gentle push, that is. Close to the speed of light, even sliding gets complicated.)

**And then there is only one way to share the push.** If momentum is to be kept, every particle must get an equal part of it. That is the fourth body's law. We invented it, but once we had asked for those things, there was nothing left to choose.

Now look at what it costs:

- **The turning is gone.** The push brought angular momentum, and the body has none.
- **It breaks the speed limit.** The far end gets its share at once, before any news could have reached it.

We asked for relativity and perfect rigidity, and got a law that breaks relativity. And real relativity insists on keeping angular momentum too. Then the body isn't allowed to turn, and isn't allowed not to. The only way out is that it doesn't exist.

So in our universe, things can turn because they can give a little. The rigid body of the textbooks is what that looks like when the giving is too small and too quick to notice.

**The full story:** [docs/LIMIT.md](docs/LIMIT.md), with the argument step by step, and why Newton's rigid body gets away with it.

## Do the numbers agree?

Mostly, and where they don't, it says so. Every prediction is listed beside what the simulation gave in [docs/MEASURED.md](docs/MEASURED.md). The physics behind them is in [docs/THEORY.md](docs/THEORY.md), the sources in [docs/research/](docs/research/PRIOR_WORK.md), and the work order in [ROADMAP.md](ROADMAP.md).

## Running it

Python 3 with numpy and matplotlib, their versions pinned in `requirements.txt`; ffmpeg for `.mp4` animations and the README's small `.gif` (without it every animation is saved as a `.gif`). The project keeps its own copy of these in `.venv`, made once:

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # .venv/bin/python on Linux and macOS
```

Then:

```
.venv/Scripts/python -I tools/run_tests.py     # every test, then the docs check
.venv/Scripts/python -I sims/01_dumbbell.py    # one simulation; its figures and CSV go to out/
```

Later, the same simulations will be rewritten in Caracal, a language that reads like Python and runs like C++, and checked against these numbers value by value.
