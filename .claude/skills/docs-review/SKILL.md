---
name: docs-review
description: Use at the end of a roadmap phase, after a large feature, or when the user asks to review the docs.
---

# Docs review

Homes and budgets: `.claude/rules/docs.md`. Shrinking: `compact-docs` skill.

1. **Placement:** read every `CLAUDE.md`, `.claude/rules/*`, skill and `docs/INDEX.md`. Move each item to its narrowest home; merge duplicates into one with links to it.
2. **Truth:** check each rule and named file or function against the repo; fix or delete what is stale (deletions listed for the user first). Every decision in `docs/THEORY.md` still matches what the user last chose; anything marked *(from memory)* is either checked in the research or listed under "Still open" there.
3. **Roadmap:** in the finished phase, keep every step's line with its checkbox and branch names, and cut the detail under it (its substeps); add "(done, dates)" to the phase's heading and a ✔ to its milestone; mark the current phase in the status line and its heading (`← current`).
4. **Architecture:** each file describes the code as it is now; history and measurements belong in `docs/BUILDLOG.md`.
5. **README and `docs/simulations/`:** each simulation's section and page still match what its script draws: rerun it (`run-sim` skill) if the shared package changed since its figures were made, and update the derived-and-measured table from the new CSVs.
6. **Theory:** each prediction in `docs/THEORY.md` has the simulation that tests it, and the README reports what came out.
7. **Memory:** project rules out of Claude's memory (they live in `CLAUDE.md`, rules or skills); duplicates merged; stale entries deleted.
8. `python -I tools/docs_check.py` passes and `--report`'s warnings are read; everything moved or cut is explained to the user.
