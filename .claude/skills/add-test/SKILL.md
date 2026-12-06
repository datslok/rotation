---
name: add-test
description: Use when writing a new test (every feature gets its tests first): a physics test in tests/ or a Python test of a tool in tools/; to create it, run it, and see it fail correctly.
---

# Add a test

How the suite works: `docs/architecture/testing.md`. CLAUDE.md rule 3: tests first, each seen to fail.

1. **Before the code:** write the test and run it against the code as it is: it must fail, for the reason expected (a missing function, a wrong value), not a typo.
2. **A physics test:** `unittest`, in `tests/test_<topic>.py`, one `test_<what_it_shows>` method per behaviour, named as a sentence (`test_a_push_through_the_centre_gives_no_spin`). A new file needs no listing.
3. **Checks:** `assertEqual` for exact values, `assertLess(abs(a - b) / abs(b), tolerance)` for a relative tolerance, with the tolerance a named constant saying where it comes from (the brief's 1e-10 for L, 0.1 % for the final ω). Never `assertAlmostEqual`'s default places: it hides the tolerance.
4. **What a physics test checks:** a law the derivation gives (L kept, L = J·d), never a number copied from an earlier run. A number copied from a run only proves the run happened.
5. **Small and fast:** the smallest lattice and fewest steps that show the behaviour; seconds, not minutes. A slow check goes in a simulation, not a test.
6. **Deterministic** (rule 10): no randomness without a fixed seed, no order between tests (each sets up what it needs).
7. **A Python test of a tool:** `unittest`, in `tools/test_<tool>.py` or beside the tool (`tools/hooks/test_claude_hooks.py`).
8. **Shared helpers** go in one helpers module in `tests/`, never copied between test files.
9. **While iterating:** the one file at low priority in Bash, with the project's Python and `-B` (the command is in `docs/architecture/testing.md`); the whole suite before committing.
10. **See it catch a bug:** once it passes, plant a bug in the code it guards (flip a sign, drop a term, use the wrong index of a bond, a global drag instead of the dashpot), and watch the test fail with the expected values. A test no planted bug can fail is rewritten. Say in the reply which bugs it caught.
11. **Several plants:** a script file written with Write (never inline backslashes in a heredoc) applies each in turn, reports a plant that did not apply, runs the tests and restores the file in a `finally`, so a crash leaves no plant behind. Delete `__pycache__` and run with `-B`. Undo by an edit or that restore, never `git checkout` on a file holding other uncommitted work.
