# Mistakes

Everything that goes wrong in Claude's work on this project: a shell that crashes, a command eaten or blocked, a bug made, a tool misread. **Rule (the user's, Dec 3 2026, from Caracal):** each goes here when it happens; one already here gets its count raised and its date updated. At 3, Claude proposes a rule, a skill or a hook that prevents it, and the line says which one was made.

Two hooks came with the setup because the same mistakes reached 3 in Caracal (its `docs/MISTAKES.md`): a heredoc holding a backslash, and a backup copied to /tmp or above the repo. Here they start at 0.

| Mistake | Count | Last | What prevents it |
|---|---|---|---|
| The commands hook went live mid-session, then `git checkout main` went back to a commit without its script: Python exits 2 on a missing file, which Claude Code reads as a block, so every shell call was refused | 1 | Dec 6 2026 | `.claude/rules/tooling.md`, "Hooks": a stub, removed by the command that leaves |
| A throwaway check in the scratchpad run at normal priority (no `nice`): the hook only sees `sims/` and `tests/`, so nothing stopped it | 1 | Dec 6 2026 | `nice -n 10` on every Python run that computes, scratch ones too |
| A scratch check sized without timing it: a dense 480 × 480 solve every step made one case take 90 s and the run minutes, with no progress shown; the user asked for seconds and something to watch | 1 | Dec 6 2026 | Time one case first; seconds by default (`.claude/rules/working.md`); a visible progress window is planned (`ROADMAP.md`, `visible-runs`) |
| A plant script with no `finally`: it crashed between planting and restoring, and left a planted bug in `rotation/progress.py`, caught and restored from its backup copy | 1 | Dec 6 2026 | Restore in a `finally` (the `add-test` skill's plant script) |
| A relative path with forward slashes given to `subprocess` (`.venv/Scripts/python.exe`): Windows reports it "not found"; two tries before diagnosing | 1 | Dec 6 2026 | `.claude/rules/tooling.md`, "Starting a program from Python" |
| A folder not yet made written as a backticked path in a doc (a rule, then `docs/figures/` in the core architecture doc): the docs check refused it | 2 | Dec 6 2026 | The docs check; a future path in plain text, saying what makes it |
| A plant's expected effect predicted without counting: one bond missing was to give 4 zero modes, but the strip has 152 bonds to spare, so it stays rigid; the right plant drops a whole family of diagonals | 1 | Dec 6 2026 | Count constraints (2N − 3 against B) before predicting what a missing bond does |
| A conservation test divided by a starting value that was 0: the push went to particle 0, at the origin, so L about the origin started at 0 | 1 | Dec 6 2026 | Divide by a scale known to be nonzero; push off the origin |
| A test's bound from an estimate not derived first: the spin's steady stretch took the rod as N − 1 spacings long, where the derivation gives N, and the test failed by 4 % | 1 | Dec 6 2026 | Derive a bound before the test uses it, and write the derivation beside it |
| A test expectation carried past where it was measured or derived: second order at c = 50, where the research had measured it only at c = 0.1; then a plan promising "with damping, energy never rises step to step", though a Verlet step's energy wobbles (caught before running) | 2 | Dec 6 2026 | A test claims a behaviour only where it was measured or derived |
| One run's number reported as a result when it sat at a threshold's edge: "the far end 0.034 % off once settled" came from a run whose wobble floor sat just under the line, and didn't hold for the other corner | 1 | Dec 6 2026 | Trace a quantity over time, or try a second case, before reporting a value read at a threshold |
| A heredoc holding a backslash (a Python edit script with `\n` in it), blocked by the hook | 1 | Dec 6 2026 | The heredoc hook; edits by Edit, scripts by Write (`.claude/rules/tooling.md`) |
| Lines cut from a test file by a range of numbers without reading the range: a constant the remaining tests used went with them | 1 | Dec 6 2026 | Read a range before deleting it; prefer Edit, or a rewrite of the whole file |
