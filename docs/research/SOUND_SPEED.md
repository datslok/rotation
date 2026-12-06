# How fast can a push travel through a body?

Research for phase 1's second step (`ROADMAP.md`, branch `sources-checked`). The relativistic form of simulation 7's bound swaps the sound speed v_s for c, the speed of light. This note checks what allows that swap, what Trachenko et al.'s "upper limit set by fundamental constants" really claims, and how fast sound travels in real materials. Checked Dec 6 2026; quotes were checked on their own pages.

## The answer in short

- **Two limits, of different kinds.** c is a hard ceiling on every *signal*, the front of a wave included. Trachenko's 36 km/s is an order-of-magnitude scale for ordinary solids and liquids, which the authors' own calculation exceeds at very high pressure.
- **Our bound needs only the hard ceiling.** The argument says the far side can't know yet, which is a statement about the first signal, so it rests on causality itself, not on any material's sound speed.
- **The gap between the two is the brief's point.** The fastest real sound is about 18 km/s, in diamond: about 1 / 17 000 of c. So spinning a real body up is limited by its sound speed long before light enters.
- **Shear is slower.** A spin-up pushes sideways, and shear waves are slower than compression waves: 12.8 against 17.5–18.3 km/s in diamond. Which of the two belongs in the bound is for the derivation step.
- **Born rigidity** was settled in the first step ([PRIOR_WORK.md](PRIOR_WORK.md), Giulini's statement of Herglotz–Noether); nothing here changes it.

## The hard ceiling: nothing outruns light

- **The requirement.** Ellis, Maartens & MacCallum, "Causality and the speed of sound", *Gen. Rel. Grav.* 39, 1651–1660 (2007), [gr-qc/0703121](https://arxiv.org/abs/gr-qc/0703121), read: "A usual causal requirement on a viable theory of matter is that the speed of sound be at most the speed of light." Matter models that break it "are ruled out as unphysical".
- **A requirement, not a theorem.** It does not follow from the energy conditions: a fluid can satisfy the dominant energy condition and still let sound outrun light (Bemfica, Disconzi & Noronha, *Phys. Rev. X* 12, 041001 (2022), seen in a search snippet only). Bludman & Ruderman, *Phys. Rev.* 172, 1286 (1968), built classical dense-matter models with sound faster than light (abstract only); Ruderman later traced this to "renormalization of a negative bare mass" (as Ellis et al. report it, §5, read).
- **What is strictly limited is the signal.** Ellis et al., §5, read: "One can have superluminal group velocities", but such a peak lasts "only until the peak catches up with the front"; in lattice models where the formula dp / dρ exceeds c², "the sound speed (i.e. the signal propagation speed) remains subluminal". Here p is the pressure and ρ the density, and dp / dρ is the square of the usual sound speed. Phase and group velocities in a medium that spreads waves out may exceed c; the front can't.
- **The stiffest possible matter.** Zel'dovich, *Sov. Phys. JETP* 14, 1143 (1962): pressure equal to energy density, p = ρc², gives sound at exactly c (as [Wikipedia, "Zeldovich equation of state"](https://en.wikipedia.org/wiki/Zeldovich_equation_of_state) states it, read; the paper not read).
- **Relativistic elastic solids.** Natário, "Rigid elastic solids in relativity", [arXiv:1912.08221](https://arxiv.org/abs/1912.08221), [doi:10.1088/1361-6382/abbd10](https://doi.org/10.1088/1361-6382/abbd10) (the DOI's prefix is *Classical and Quantum Gravity*'s), read: "in relativity, however, the speeds of sound cannot be greater than the speed of light, and so a relativistic rigid body should be defined as one where this maximum limit is attained." He defines rigid bodies by their longitudinal speed equalling c, and "their transverse speeds of sound are all strictly smaller than the speed of light". One exception: a sigma-model solid in his §5.2 has both speeds equal to c. This agrees with McCrea (1971, in [PRIOR_WORK.md](PRIOR_WORK.md)): no ordinary material carries all its waves at c.
- **Where real sound comes near c.** Only in neutron-star cores. Bedaque & Steiner, "Sound velocity bound and neutron stars", *Phys. Rev. Lett.* 114, 031103 (2015), [arXiv:1408.5116](https://arxiv.org/abs/1408.5116), read: "Causality implies an absolute bound v_s ≤ 1" (with c = 1). Their conjectured tighter bound, c / √3, is in "strong tension" with stars of two solar masses. Tews et al., *ApJ* 860, 149 (2018), [arXiv:1801.01923](https://arxiv.org/abs/1801.01923), expect sound speeds "possibly reaching values closer to the speed of light" a few times above nuclear density (search snippet only).

## Trachenko's scale: about 36 km/s

Trachenko, Monserrat, Pickard & Brazhkin, "Speed of sound from fundamental physical constants", *Science Advances* 6, eabc8662 (2020), [doi:10.1126/sciadv.abc8662](https://doi.org/10.1126/sciadv.abc8662), [arXiv:2004.04818](https://arxiv.org/abs/2004.04818). Read in the arXiv HTML (v2); the journal page refused the fetch.

- **The formula,** their eqs. (1) and (9): v_u = α (mₑ / 2mₚ)^½ c ≈ 36 100 m/s. In words: the fine-structure constant α (about 1 / 137, the strength of electromagnetism), times the square root of half the electron's mass over the proton's, times c. It comes from the sound speed of a solid held together by bonds of about one Rydberg (the hydrogen atom's binding energy) at a spacing of about one Bohr radius, made of the lightest atom.
- **What it bounds:** the abstract says it "provides the upper bound for the speed of sound in condensed phases", meaning solids and liquids. The speed meant is the longitudinal one: "The longitudinal speed of sound is v = (M / ρ)^½", with M the longitudinal modulus.
- **How strict it is.** Not a strict inequality; the authors' own words:
  - The factor f^½ in their estimate "is about 1-2 and can be dropped in an approximate evaluation".
  - "The approximations may affect the numerical factor in Eqs. (4) and (9)."
  - Pressure is left out: their evaluation "applies when the enthalpic term is relatively small", and "including the pressure effect would increase v_u considerably at pressures in Fig. 3".
- **Its own exception.** Their calculation for atomic metallic hydrogen, 250 to 1000 GPa: "the calculated v remains below v_u in a wide pressure range and starts increasing above v_u only above very high pressure of about 600 GPa". That is about 6 million atmospheres; a calculation, not a measurement.
- **The real materials:** "v_u is about twice as large as v in diamond, the highest speed of sound measured at ambient conditions (the in-plane speed of sound in graphite is slightly above v in diamond". Across 36 elements the speed falls with atomic mass A roughly as v_u / A^½.
- **Responses:** no formal comment or critique was found (a negative search, not proof). Trachenko's review, *Advances in Physics* 70, 469 (2023), [arXiv:2211.13342](https://arxiv.org/abs/2211.13342), restates it.
- **So the brief's line needs care.** The brief calls it an "upper limit set by fundamental constants" and says deformation is the bottleneck "in every material". Sound in ordinary matter sits below about 36 km/s to within a factor of order one, and that is enough for the brief's point. It is not a law, and the authors say so.

## Real sound speeds

Room temperature and ambient pressure. v_L is the longitudinal (compression) speed, v_T the transverse (shear) one; "R" means read on the source page, "I" computed here from constants read there.

| Material | Density (g/cm³) | v_L (km/s) | v_T (km/s) | Source |
|---|---|---|---|---|
| Diamond, along [100] | 3.516 | 17.54 R | 12.83 R | Sorokin et al., *J. Sib. Fed. Univ. Math. Phys.* (2013), [page](https://cyberleninka.ru/article/n/experimental-investigation-of-the-linear-and-nonlinear-elastic-properties-of-synthetic-diamond-single-crystal) |
| Diamond, along [110] | 3.516 | 18.33 R | 12.83 R and 11.66 R | the same |
| Diamond, polycrystal (average) | 3.516 | 18.2 I | 12.4 I | from the same elastic constants |
| Cubic boron nitride, [100] | 3.48 | 15.4 I | 11.7 I | constants from *J. Appl. Phys.* 76, 832 (1994) (snippet) |
| Beryllium | 1.85 | 12.89 R | 8.88 R | CRC Handbook, via [Wikipedia](https://en.wikipedia.org/wiki/Speeds_of_sound_of_the_elements) |
| Silicon carbide, sintered | 3.16 | 11.82 R | 7.52 R | [NIST SRD 150](https://srdata.nist.gov/CeramicDataPortal/Pds/Scdscs) |
| Sapphire, along its axis | 3.99 | 11.1 R | 6.04 R | via [Wikipedia, "Speed of sound"](https://en.wikipedia.org/wiki/Speed_of_sound) |
| Stainless steel 304 | 7.83 | 5.91 R | 3.42 R | the same |
| Aluminium, rolled | 2.70 | 6.42 R | 3.04 R | CRC, via Wikipedia |
| Fused silica | 2.20 | 5.5–6.0 R | 3.75 R | two sources 8 % apart |
| Water, 20 °C | 1.00 | 1.48 R | none | Wikipedia, "Speed of sound" |

- **A trap in the tables:** several popular pages give diamond 12 km/s, which is its shear speed, not its compression speed.
- **For isotropic solids** (Kinsler et al., *Fundamentals of Acoustics*, 4th ed. (2000), as Wikipedia cites it): v_L = √((K + 4G/3) / ρ), v_T = √(G / ρ), and for a thin bar √(E / ρ), with K the bulk modulus, G the shear modulus and E Young's modulus. Since K + 4G/3 > G, shear is always the slower wave in such a solid.

## What this means for simulation 7

Claude's reasoning, to be derived properly in the minimum-strain step; the choices are the user's.

- **The relativistic bound rests on causality, not on v_s ≤ c.** "The far side can't know yet" is a statement about the first signal, and no signal outruns light. That is the strict form, so the relativistic step holds even for exotic matter.
- **Which speed in the Newtonian twin.** The first signal to arrive is the compression wave, but a spin-up pushes sideways, which shear carries. The lattice has both (the next roadmap step derives them). The derivation must say which one sets the crossing time, and simulation 7 can test it: the two predictions differ by (v_L / v_T)², about 2 in diamond and 3 for a triangular lattice of central springs (derived since: (9/8) / (3/8) = 3, [LATTICE.md](LATTICE.md)).
- **The scale of the real world.** With ε_break = 1 % and R = 1 m, α_max ≈ 2ε_break v² / R² is about 2·10¹⁵ rad/s² with v = c, and about 3·10⁶ to 7·10⁶ rad/s² with diamond's 12.8 to 18.3 km/s. Real bodies give way nine orders of magnitude before light matters.
