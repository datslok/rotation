# The origin of rotation

Have you ever wondered why things can turn at all, and why they keep turning once they've started? Newton's three laws don't quite say. "Equal and opposite" isn't enough.

The answer has a twist. Our universe has a speed limit, the speed of light, and in a universe like that, a perfectly rigid thing could never start to turn. **Things can turn because they can give a little.**

So what does it mean to be perfectly rigid? And can such a thing exist? This is my attempt at finding out, and at explaining why.

Let's start with a stick. Push one end and the whole stick turns. It looks as if the far end knows at once. It doesn't.

[![The wave crossing the rod](docs/figures/rod_wave_magnified.gif)](https://datslok.github.io/rotation/videos/rod_wave_magnified.mp4)

▶ [Watch it larger, as a video](https://datslok.github.io/rotation/videos/rod_wave_magnified.mp4)

The push goes in at the lower left corner. Each bit of the stick pushes and pulls on the bits beside it, and that is how the news travels: as a deformation, at about the speed of sound in the material. Until it arrives, the far end just lies there, because as far as it knows, nothing has happened.

So a stick can't just start to turn. It has to bend first. You never see it, because the bend is tiny and the news is quick: sound crosses a metre of steel in about a sixth of a millisecond. Here the motion is drawn 100 times larger than it is.

**Turning as one solid piece is what's left when the bending has settled.** The equations of rotation in the textbooks aren't wrong. They describe how the story ends, and skip the part where it happens.

This project simulates that part. Its bodies are made of particles joined by springs, with a small damper along each spring, a *dashpot*, like the one that stops a door from slamming. A spring knows only the two particles it joins. Nothing in it says "turn".

In the pictures of rods, red springs are stretched and blue ones squeezed. In the graphs, what the theory predicts is dashed or dotted and what the simulation gave is solid, even where they disagree. A ▶ means there is a video to watch.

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

## What if the stick were stiffer?

Then the news travels faster. With springs 100 times stiffer, sound crosses the rod in a tenth of the time, and the far end hears about the push ten times sooner.

So does a stiffer rod end up turning differently? Here are rods with springs up to 10,000 times stiffer:

![However stiff, every rod ends at the same spin](docs/figures/stiffness_omega.png)

As graphs go it isn't much to look at, and that is the point. Every rod ends at the same spin. The stiffness decides *when* a body turns, never *whether*, and never how fast it ends up turning.

**The full story:** [docs/simulations/STIFFNESS.md](docs/simulations/STIFFNESS.md), with why stiff springs alone can't calm the far end down.

## Does it matter where you push?

Flick a pencil at its tip and it spins. Flick it in the middle and it only slides.

[![The nearer the centre the push lands, the less the rod turns](docs/figures/three_places_t150.png)](https://datslok.github.io/rotation/videos/three_places.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/three_places.mp4)

The springs get this right without being told. Push twice as far from the centre, and the rod ends up turning twice as fast. Push through the centre, and it bends like a bow, its middle leaving before its ends have heard, and then slides off without turning at all.

Now for the strange part: all of them slide equally fast. You might expect a push at the end to slide the rod more slowly, since it has to pay for the turning too. It doesn't. Sliding and turning are separate accounts, and the push pays in full to both. The energy for the turning comes out of what would have become heat.

**The full story:** [docs/simulations/WHERE_YOU_PUSH.md](docs/simulations/WHERE_YOU_PUSH.md), with how to push a rod through its centre when no particle sits there.

## So when is the textbook right?

Textbooks have one rule for how a push sets a body turning, τ = Iα. It says that the turning effect of the push, τ, is the moment of inertia, I, times how quickly the spin grows, α. There is no bending in it anywhere. So when can you trust it?

[![A rod that was hit whips about; one pushed slowly stays straight](docs/figures/two_pushes_t480.png)](https://datslok.github.io/rotation/videos/two_pushes.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/two_pushes.mp4)

Both rods get the same push in total. The left one gets it all at once, like a blow from a hammer, and whips about: at this moment its far end turns more than five times as fast as the rule says. The right one is pushed slowly and smoothly, and follows the rule so closely that it could pass for a solid stick.

Pushing for a long time isn't enough, though. A push that is switched on in an instant starts with a jolt, however long it lasts. What the rule needs is a force that *changes* slowly, so that the bend has time to keep up.

Most pushes in daily life are slow in that sense. That is why you can open doors without thinking about sound waves.

**The full story:** [docs/simulations/SLOW_AND_FAST.md](docs/simulations/SLOW_AND_FAST.md), with how quickly the rule gets better as the push gets slower.

## What lets a thing turn at all?

The springs do one thing that is easy to miss: they pull *along* the line between two particles, never across it. To see how much hangs on that, let's break it.

Both rods below are the same, with the same push. But the right one has an extra damper on every spring, an invented one, whose forces point sideways.

[![Two rods after the same push: only the one with real forces is still turning](docs/figures/giving_up_t1100.png)](https://datslok.github.io/rotation/videos/giving_up.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/giving_up.mp4)

The left rod turns and keeps turning. The right one starts to turn, and then gives up. Nobody touched it. It still slides as fast as the other one, but its angular momentum has vanished into nowhere, which angular momentum is not supposed to do.

So a thing can keep turning because the forces inside it point the right way.

**The full story:** [docs/simulations/WRONG_FORCE.md](docs/simulations/WRONG_FORCE.md), with how fast the turning dies, and why real friction, which does act sideways, gets away with it.

## How little can a thing bend?

Spin up a merry-go-round by its edge, and its middle comes along. Something has to drag it along, and that something is the bending of everything in between.

[![A suddenly pushed wheel beside a gently pushed one](docs/figures/two_wheels_t0.5.png)](https://datslok.github.io/rotation/videos/two_wheels.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/two_wheels.mp4)

The left wheel has just been pushed suddenly, all around its rim. The orange spokes were straight a moment ago. Now their outer ends have moved, and the middle still knows nothing about it. The darker the blue, the more bent the wheel is there. (The motion is drawn 30 million times larger. It was a very polite push.)

A gentle push bends the wheel less, but never by nothing. Every ring has to drag along all that is inside it, so there is an amount of bending you can't get below by being gentle. It grows with how quickly you spin the wheel up, and with the *square* of its size.

And if it can only bear so much bending, there is a fastest way to spin it up:

[![A whole wheel beside a cracked one](docs/figures/breaking_t4.0.png)](https://datslok.github.io/rotation/videos/breaking.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/breaking.mp4)

Here a spring snaps when it is stretched too far. The right wheel is pushed just hard enough to snap one. Its neighbours must then carry its load as well, so they snap too, and the wheel tears itself apart. The left wheel got 10 % less push, and it survives the bending. Make the wheel twice as big, and you have to be about four times as gentle.

**The full story:** [docs/simulations/WHEEL.md](docs/simulations/WHEEL.md), with the formula, small wheels that cheat, and how to turn a wheel without bending it.

## Why does anything have to give at all?

Push a long train from behind. The wagon at the front can't move yet, because the news hasn't reached it. But Newton's second law says that the train's centre of mass starts moving at once.

The middle of the train has to move, and the front can't. So the train gets shorter:

[![Newton's rigid train above a train of springs, squeezed, their centres level](docs/figures/train_t0.9.png)](https://datslok.github.io/rotation/videos/train.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/train.mp4)

The orange lines are the two centres of mass, and they move together. In Newton's rigid train, above, every wagon knows at once. The train of springs has to bunch up to keep pace.

This argument never asks what the train is made of. All it needs is that news takes time. The simulation confirms that from the other side: let the news run ahead of the sound, through very strong dashpots, and the train gets away with a sixth of what was the least possible squeeze. **It is the speed limit that forces things to give.**

**The full story:** [docs/simulations/TRAIN.md](docs/simulations/TRAIN.md), with how much a train must give at the very least, and what the speed of light has to say about it.

## Do you ever get to Newton's rigid body?

Newton's rigid body turns the instant it is pushed. Real things can't do that, but stiffer ones come closer. So keep going, and see where it leads.

[![Springs, stiffer springs, Newton's rigid body and the even split, at t = 150](docs/figures/stiffer_to_newton_t150.png)](https://datslok.github.io/rotation/videos/stiffer_to_newton.mp4)

▶ [Watch the video](https://datslok.github.io/rotation/videos/stiffer_to_newton.mp4)

All four get the same push, up on the lower left corner. The first two are simulated. The second has springs 100 times stiffer, and does the same bending, ten times smaller and ten times sooner. Keep making it stiffer, and you get as close as you like to the third: Newton's rigid body, drawn here from its formula.

All three have the same angular momentum, the push's. Springs can't change it, however stiff they are, so nothing gets lost on the way.

The fourth one is different. It follows an invented law, where every particle gets an equal share of the push. It is as rigid as Newton's body and just as instant, and it only slides. So being instant isn't what makes Newton's body turn. What matters is how the push is shared, and stiffer springs never lead to sharing it evenly.

Then where does that law come from?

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
