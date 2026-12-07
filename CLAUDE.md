# Rotation

Simulations showing that rigid-body rotation is what's left once deformation has settled: a body's parts push each other only through bonds, at a finite speed, and the equations of rotation are the slow limit of that. Python first; later a showcase for Caracal. What it is: `README.md`.

Same workflow as the user's Caracal and ClowderOS (local paths: `CLAUDE.local.md`). Read other projects freely, never modify them.

**Status:** phases 0 (setup), 1 (research and the derivation), 2 (the shared core), 3 (the dumbbell and the rod), 4 (the limit) and 5 (when τ = Iα holds, the wrong force law) done; phase 6, the least a body must bend, current. Work order: `ROADMAP.md`. The user's first brief: `project.md`, a starting point, not a contract (the user's words, Dec 6 2026). The physics as decided: `docs/THEORY.md`.

## Run and test

| Command | Does |
|---|---|
| `.venv/Scripts/python -I tools/run_tests.py` | Every test, then the docs check, at low priority (`docs/architecture/testing.md`) |
| `nice -n 10 .venv/Scripts/python -I sims/<file>.py` | One simulation (`run-sim` skill); figures, animations and CSVs go to `out/` |
| `python -I tools/visible_run.py <script> [args]` | Any run of more than a few seconds, in a window on the user's screen with a progress bar (`docs/architecture/visible-runs.md`) |
| `python -I tools/docs_check.py` | The docs check alone; `--report` for the end-of-phase warnings |

What imports numpy or matplotlib runs on the project's own Python, `.venv/Scripts/python`; the tools use only the standard library and run on plain `python`. Once per clone: `git config core.hooksPath tools/githooks` (`docs/architecture/personal-check.md`), and the `.venv` made from `requirements.txt` (`docs/architecture/testing.md`).

## Hard rules

1. **IMPORTANT: physics and design decisions are the user's.** The model (bonds, damping, integrator, units), dependencies and anything that changes what a figure claims. Explain in plain words with examples, give each option's pros and cons and a recommendation, one decision at a time. Recommend the better design, never the easier one for ease.
   - Record each decision in `docs/THEORY.md` (or its split-offs, `docs/METHOD.md` and `docs/SHOWING.md`) with its date ("the user's choice") the same turn; a standing rule in bold.
2. **IMPORTANT: research before building anything new,** with sources, saved in `docs/research/` when substantial. Facts from memory are marked *(from memory)* until checked. Explain the plan; build after the user's go. New work goes on `ROADMAP.md` before any code.
3. **Tests first, and each seen to fail:** plant a bug, watch the test catch it, undo it (`add-test` skill). Routine tests take seconds.
4. **IMPORTANT: two failed tries, then stop and consult the user.** Never a third blind attempt.
5. **IMPORTANT: honest results.** Each figure says what the derivation predicts and what the simulation gave, both labelled, even when they disagree. Never tune parameters until a prediction "comes out"; never draw an expected answer as a result (`.claude/rules/physics.md`).
6. **IMPORTANT: angular momentum is never faked.** Internal forces are central, damping is a dashpot along each bond, never drag on velocities; the integrator keeps L to rounding. Any change here is a rule-1 decision.
7. **No duplication:** search before writing; each parameter in one named place, each formula in one function. Exception: speed, with a comment.
8. **Branches:** one per roadmap item, descriptive commits, merged into `main` with `--no-ff`, pushed, deleted (`merge-branch` skill). Finished work merges without asking. Commits are authored by the user only, never with AI attribution.
9. **No personal information in the repo** (emails, home paths, usernames), so it can go public. Git's hooks check every commit (`docs/architecture/personal-check.md`).
10. **Deterministic:** the same script gives the same numbers in the same order, so a Caracal run can be compared value by value. Random starts only from a fixed seed.
11. **IMPORTANT: close every program you start, in the same step:** every run has a timeout; no turn ends with one running. Matplotlib draws off screen (`Agg`); a window only when the user asks. Simulations and tests run at low priority (`nice -n 10`; a hook checks), so the user's calls and games keep the CPU.
12. **Outside code: numpy and matplotlib only,** with ffmpeg for `.mp4` (a `.gif` when it's missing), pinned in `requirements.txt` and installed in the project's `.venv` (the user's choice, Dec 6 2026). Anything else needs the user's go and is added here.

## Conventions for the Python

- **Caracal-ready:** plain functions on numpy arrays; no classes with inheritance, no dynamic tricks, no pandas. Physics in pure functions (state in, forces out), apart from plotting. Fixed-size float64 arrays; bonds as an array of index pairs.
- **Names follow the maths:** `omega`, `tau`, `L`, `I` in code, with `ω`, `τ` in comments and docs, so Caracal can swap in its Unicode names one for one.
- **Readable by a human first:** short functions doing one thing, early returns, plain over clever. Names spelled out (`bond_strain`, not `bs`), except the maths' own symbols.
- **Comments say why, never what,** in plain, conversational English and short sentences.
- PEP 8, 4 spaces, 120 columns. Text files UTF-8 with LF line endings (`.gitattributes`); Python opens them with `encoding="utf-8"`.
- **Every run writes its numbers to CSV** in `out/`, beside its figures.
- Match the code around you.

## Docs

- **Where each fact goes, how docs are written, budgets:** `.claude/rules/docs.md` (loads when editing any `.md`).
- `docs/THEORY.md` is the truth for the physics as decided; `ROADMAP.md` for unbuilt work (a step split into substeps lists them under it, indented; each step's commit ticks or rewrites its line).
- **Never lose meaning:** over budget, move facts to their home or split the file; never trim meaning away (`compact-docs` skill).
- End of a phase: `docs-review` skill.
- **Every mistake in Claude's work goes in `docs/MISTAKES.md`** (a crash, a command eaten, a bug, a tool misread), or raises its count there; at 3, propose a rule, skill or hook against it.
- End each session with "where we stopped, what's next"; "new session" or a session's end: `new-session` skill.
- **A rule, not a memory:** before saving a memory, ask whether it could be a rule instead (CLAUDE.md, a rule in `.claude/rules/`, a skill, or a hook if a script can check it). If so, write it there. Memory keeps only dated reminders and private facts that can't go in the public repo.
