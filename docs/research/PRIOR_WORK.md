# Prior work: spinning a body up needs it to bend, but how much?

Research for phase 1's first step (`ROADMAP.md`, branch `prior-work`). Its question is whether the bound behind simulation 7 is already in the literature: a peak strain of at least about αR² / 2c² to change a body's rotation, and the maximum angular acceleration of about c² / R² that follows. Here α is the angular acceleration, R the body's size and c the signal speed (light, or the sound speed v_s in the Newtonian twin). Checked Dec 6 2026. Each source says how much of it was read; anything not read on its own page is marked.

## The answer in short

- **Not found in the sources checked:** a strain bound in α, or a maximum angular acceleration of about c² / R². Nothing here is called new (the user's rule, `docs/THEORY.md`).
- **The closest relatives:**
  - **Medina (2006):** the same crossing-time argument, made for a straight-line push. It gives a < c² / 2R, but no strain and no rotation.
  - **The Born-rigid rod:** it holds together only for a front acceleration below c² / L.
  - **Engineering's "acceleration stresses" in disks:** these give the Newtonian twin's scaling with no causality argument at all (see "What this means for simulation 7").
- **Grøn (1979), read in full, says the opposite:** in his spin-up the stresses "are independent of the angular acceleration". His program is imposed from outside and leaves the material out.
- **Still unread:** the papers that treat the spinning disc as an elastic body (Clark 1947, Cavalleri 1968, McCrea 1971). Grøn's summaries put them on the final speed, not on α.

## Born rigidity and the Herglotz–Noether theorem

- **Born rigidity** is the most rigid motion relativity allows: neighbouring bits of the body keep their distance, measured in the frame moving with them. Formally, the flow of the body's worldlines has no expansion and no shear. Sources: Born, *Ann. Phys.* 335 (30), 1–56 (1909) and *Phys. Z.* 10, 814–817 (1909); stated so in Giulini, "The Rich Structure of Minkowski Space", in Petkov (ed.), *Minkowski Spacetime: A Hundred Years Later*, Springer (2010), [arXiv:0802.4345](https://arxiv.org/abs/0802.4345), Prop. 17 ("rigid iff u is of vanishing shear and expansion"). Read on the page.
- **The theorem** (Herglotz, *Ann. Phys.* 336 (31), 393–415 (1910); F. Noether, *Ann. Phys.* 336 (31), 919–944 (1910); the Noether here is Fritz, not Emmy): Giulini's Theorem 18 reads "A rotational rigid motion in Minkowski space must be a Killing motion". In other words, a Born-rigid body that rotates can only rotate steadily, and "we cannot put a body rigidly into rotational motion". It can still start moving in a straight line rigidly. In Giulini's words, the rigid body in special relativity "has only three instead of six degrees of freedom". Read on the page; the original papers were not read. The two numbers per volume are the old and new numbering of the same volume.
- **Born's own bound:** a rigid body's proper acceleration b must stay below c² / R, where R is the radius of a sphere holding the body ([Wikipedia, "Born rigidity"](https://en.wikipedia.org/wiki/Born_rigidity), citing Born's *Phys. Z.* paper; read on Wikipedia only).
- **What these settle:** spin-up must deform the body. They say nothing about *how much*.

## Ehrenfest's paradox

- **The paradox** (Ehrenfest, "Gleichförmige Rotation starrer Körper und Relativitätstheorie", *Phys. Z.* 10, 918 (1909)): a spinning disc's rim moves along itself, so it should contract by the factor γ, while the radius moves crosswise and shouldn't. [Wikipedia, "Ehrenfest paradox"](https://en.wikipedia.org/wiki/Ehrenfest_paradox), read: "an object cannot be spun up from a non-rotating state while maintaining Born rigidity."
- **The rim strain of about v² / 2c²** is derived, not quoted: the rim's proper length is 2πRγ, and γ ≈ 1 + v² / 2c² for a rim speed v small against c. No source states it in those words. It depends on the final rim speed, not on α.

## Grøn (1979) and Pascual-Sánchez et al. (2004)

- **Grøn,** "Relativistic description of a rotating disk with angular acceleration", *Found. Phys.* 9, 353–369 (1979), [doi:10.1007/BF00708527](https://doi.org/10.1007/BF00708527). **Read in full** (Dec 6 2026, a library copy).
  - **No Born-rigid spin-up, §3.1:** neighbouring rim points would each have to start later than the one behind, which, around the whole rim, contradicts itself, so "special relativistic kinematics alone forbids a transition of the disk from rest to rotation while maintaining a Born rigid motion".
  - **The program is imposed from outside, §3.2:** "all points of the periphery have identical motion as observed in I" (I is the lab frame), driven by tangential blows given simultaneously, with α constant. That leaves no room for a signal crossing the body.
  - **The rim stretches by γ, eqs. 11 and 13:** its proper length is γ·2πa (a is the radius, γ that of the rim speed). Grøn calls this "a purely kinematical result of the acceleration program": "In order to tell what would happen with a real disk during angular acceleration, one would have to know the elastic properties of the disk."
  - **Against α, twice:** the geometry "depends on the angular velocity only, being independent of the angular acceleration" (p. 359); the tangential Dewan–Beran stresses "are independent of the angular acceleration, depending on the velocity of the elements, as observed in I, only" (p. 362).
  - **A speed limit, not an acceleration limit:** γ turns imaginary at a rim speed of c, so ω < c / a (p. 360).
  - **His dynamical leads,** not read: Clark, *Proc. R. Soc. Ed.* 62A, 434 (1947), who found that a dilatation can't travel faster than c; Cavalleri, *Nuovo Cimento* 53B, 415 (1968), the disc breaking up as its rim nears c "independent of its elastic properties"; McCrea, *Nature* 234, 399 (1971). Grøn summarises all three as about the final speed.
- **What citing papers add:**
  - **The rim stays stretched** after the spin-up. Rizzi & Ruggiero, "Space geometry of rotating platforms: an operational approach", *Found. Phys.* 32, 1525 (2002), [gr-qc/0207104](https://arxiv.org/abs/gr-qc/0207104), §2.2: no acceleration program "which keeps the rest length of every element of the disk periphery constant" exists.
  - **Pascual-Sánchez, San Miguel & Vicente,** "Geometry of an accelerated rotating disk", *Gen. Rel. Grav.* 36, 2075–2083 (2004), [gr-qc/0312087](https://arxiv.org/abs/gr-qc/0312087): they integrate the motion of neighbouring rim points numerically for Grøn's program and find "complete agreement" with him. The motion "is not Born-rigid in the acceleration period". The paper has no material, no sound speed, no breaking and no bound.
- **What this means:** in this line of work, α sets how *fast* the rim's strain builds, not how *much* there is in the end. That is a different mechanism from ours, which is causality inside the body.
- **Not read:** Grøn's earlier "Relativistic description of a rotating disk", *Am. J. Phys.* 43, 869–876 (1975), and his review "Space geometry in rotating reference frames: a historical appraisal", in Rizzi & Ruggiero (eds.), *Relativity in Rotating Frames*, Kluwer (2004), 285–333. Nor Dewan & Beran (1959), below.

## The straight-line twin: the rigid rod's c² / L

- **A Born-rigid rod accelerating along its length:** each point needs a different acceleration. The rear must accelerate harder than the front, and the rear sits at a distance c² / a_rear from the Rindler horizon. [Wikipedia, "Rindler coordinates"](https://en.wikipedia.org/wiki/Rindler_coordinates) (read) says a rod pushed at its rear "must accelerate a bit harder than the leading endpoint, or else it must ultimately break". It cites Rindler, *Am. J. Phys.* 34, 1174 (1966), and Misner, Thorne & Wheeler, *Gravitation*, §6.6.
- **The exact condition:** L < c² / a_front. Push at the rear and any length can stay rigid, with the front's acceleration falling as a / (1 + aL / c²). Give the front an acceleration a and the rear's needed acceleration grows without limit as L nears c² / a. This follows from the Bell's-spaceship page's formula α₂ = α₁ / (1 + α₁L′ / c²) (read). The brief's "a ≈ c² / L" holds with "a" meaning the front's acceleration.
- **Bell's spaceships** (Dewan & Beran, *Am. J. Phys.* 27, 517–518 (1959); Bell, "How to teach special relativity" (1976), reprinted in *Speakable and Unspeakable in Quantum Mechanics*, ch. 9): a string between two ships with equal accelerations stretches by γ − 1 ≈ v² / 2c². This is derived from the page's γL, not quoted. Again it depends on speed, not on acceleration.
- **Natário,** "Relativistic elasticity of rigid rods and strings", *Gen. Rel. Grav.* 46, 1816 (2014), [arXiv:1406.0634](https://arxiv.org/abs/1406.0634), read. A "rigid" rod is one whose sound speed equals c, and its equation of motion is then the wave equation. A rod pushed by a constant force at its rear starts moving, while "a compression wave propagates along the rod at the speed of light". It cycles between compression and rarefaction and is never at rest in its own frame.
  - **Its fully compressed length** is l₀√((1 − v) / (1 + v)), so its strain is about v / c for small v. That reading is ours, not the paper's.
  - **With its average rear acceleration** a = u eᵘ / l₀ (in units with c = 1), where v = tanh u, that is a strain of about aL / c². This is the straight-line counterpart of αR² / c². Also our reading.
- **Medina,** "Radiation reaction of a classical quasi-rigid extended particle", *J. Phys. A* 39, 3801–3816 (2006), [physics/0508031](https://arxiv.org/abs/physics/0508031), read. It makes our argument for a straight-line push: "The speed change during the time that a signal takes to traverse the particle should be negligible with respect to the speed of sound". With the sound speed at its maximum, c, this gives a < c² / 2R, "an immense bound even for macroscopic particles". It also gives a bound on how fast a may change, ȧ / a ≪ c / 2R. It excludes deformation explicitly, so it sets a condition and gives no strain.
- **Toller,** "Maximal acceleration, maximal angular velocity, and causal influence", *Int. J. Theor. Phys.* 29, 963 (1990), [doi:10.1007/BF00673683](https://doi.org/10.1007/BF00673683). **Abstract not reached**; seen only in a search snippet: a rigid sphere of radius r "cannot have an angular velocity larger than c/r or an acceleration larger than c²/r". These are limits on speed and on straight-line acceleration, not on angular acceleration, and no strain appears.

## The Newtonian side

- **A step in speed sends a wave:** push the end of an elastic bar to speed v, and the strain behind the wave is v / v_s, with stress ρv_s v. This is *(from memory)*, derived from the travelling wave u = f(x − v_s t). Search snippets on Hopkinson-bar work agree. It is to be checked against Kolsky, *Stress Waves in Solids* (1953), or Graff, *Wave Motion in Elastic Solids* (1975), neither of them read.
- **Acceleration stresses in disks:** Reid, "On the influence of acceleration stresses on the yielding of disks of uniform thickness", *Int. J. Mech. Sci.* 14, 755–763 (1972), [doi:10.1016/0020-7403(72)90013-6](https://doi.org/10.1016/0020-7403(72)90013-6). The abstract was read: "Angular acceleration produces shear stress components in rotating disks", and it finds "the least time in which a given disk can be run up to its maximum speed without producing plastic deformation". That is a maximum angular acceleration set by the material's strength, worked out quasi-statically, with no waves. Srinath & Reddy, *Int. J. Mech. Sci.* 16, 593–596 (1974), extend it (catalogue abstract only).
- **Torsional waves** from a suddenly applied torque have an engineering literature, for example Goodier & Jahsman, cited in DTIC report AD0642499, seen in snippets only. No limit on α was seen there.

## What this means for simulation 7

This section is Claude's reasoning, not a source. It is to be derived properly in the minimum-strain step, and the choices it raises are the user's.

- **The Newtonian twin's scaling is ordinary elasticity.** Spin a body up slowly with angular acceleration α. Its outer parts need a force of about ρ·αR per unit volume, so the shear stress near the axis is about ρα R². Dividing by the shear modulus, about ρv_s², gives a strain of about αR² / v_s². That is the same scaling as the causal bound, here without any crossing time. Reid's result is this, worked out exactly for a disc. So peak strain ∝ αR² / v_s² is not expected to be new; simulation 7 measures its prefactor, and whether fast spin-ups exceed the slow ones.
- **The relativistic version then follows in one line:** every material has v_s ≤ c, so its strain is at least about αR² / c². Each piece is known (acceleration stresses, and causality capping the sound speed; Trachenko et al. 2020 for the real cap, checked in the next step). The combination, with the maximum α of about c² / R² that follows, was not found in the sources checked.
- **What a careful bound would add over a scaling:** a prefactor that holds for every way of pushing, and for any shape and material. That's what the causal argument offers, and what simulation 7 tests in the lattice.

## Still to read, and how

- **Clark (1947), Cavalleri (1968), McCrea (1971):** the elastic treatments of the spinning disc, the likeliest remaining home for a bound in α. The user has library access for paywalled papers.
- **Dewan & Beran (1959)** and **Grøn (1975),** for whether either quantifies strain against acceleration.
- **Toller (1990):** its abstract, to confirm the snippet.
- **Kolsky or Graff,** for the v / v_s strain of a bar.
