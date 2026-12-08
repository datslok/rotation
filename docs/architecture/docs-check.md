# The docs check

Covers: `tools/docs_check.py`, `tools/test_docs_check.py`

A Python script that keeps the docs true and small, so the rules in `.claude/rules/docs.md` are checked rather than remembered. Ported from Caracal's, without the checks only its C++ needs (include layers, the OS clock, lesson links, its cheat sheet's budget).

| Command | Does |
|---|---|
| `python -I tools/docs_check.py` | Every check; prints each problem as `docs: file:line: what`; exit code 1 on any. Git's `pre-commit` hook runs it after the personal check, so a commit leaving the docs broken fails; it reads the working tree, not only what is staged |
| `python -I tools/docs_check.py --report` | Warnings for the end-of-phase docs review; never fails |
| `python -I tools/test_docs_check.py` | The check's own tests |

Every limit is a named constant at the top of the script.

## The checks

| Check | Fails when |
|---|---|
| Budgets | Root `CLAUDE.md` past 8 KB; a folder `CLAUDE.md`, rule or skill past 4 KB; `README.md`, `docs/THEORY.md`, an architecture, research or simulation file past 20 KB; the build log or a part of it (`docs/buildlog/`) past 30 KB |
| Rule lines | A prose line past 400 characters in a file Claude reads as rules (`CLAUDE.md` files, rules, skills); tables and code blocks exempt |
| Roadmap steps | A `ROADMAP.md` step or substep past 120 characters of prose; code spans and link targets do not count |
| Paths | A path in backticks in a current doc does not exist (below) |
| Index | A doc under `docs/` has no link in `docs/INDEX.md`, its target written from there |
| Coverage | A code file (`.py`, `.ps1`, `.md`) in `rotation/`, `sims/`, `tests/` or `tools/` is on no architecture file's `Covers:` line |
| Repeats | Twelve identical words in a row in two current docs (one fact with two homes) |

**Current docs** are the ones saying how things are now: `CLAUDE.md` files, rules, skills, `README.md`, `docs/INDEX.md`, architecture files and the simulations' pages (`docs/simulations/`). The roadmap, build log, theory and research name what is planned or gone, so paths, repeats and the report skip them. Fenced code blocks are skipped everywhere: they hold examples, not claims.

## What counts as a path

A code span is a path when it names a repo file or folder: it has a `/`, or it is a bare name ending in `.md`, `.py` or `.ps1`, and it holds a letter. Not paths: placeholders (`<name>`), wildcards, commands (spaces, leading `-`), Windows paths, home folders (`~/`), links, and the generated, git-ignored folders `out/` and `.venv/`.

- **Found** from the repo root or the doc's own folder, with or without `.py` (a module by its stem); a bare name anywhere in the repo.
- **Planned folders:** the folders the check reads (`rotation/`, `sims/`, `tests/`, `tools/`) and the doc folders the rules name before their first file (`docs/buildlog/`, `docs/research/`) may be named before they exist; a file inside them may not.

## Repeats

Shingling (Broder 1997, how search engines spot copied pages): each run of twelve lowercase words, punctuation, line breaks and the addresses of links ignored, is a dictionary key. A run already seen in another doc is a repeat. The cost grows with the words read, not with pairs of docs. A repeat within one doc passes; each pair of docs is named once.

## The report

`--report` warns, in current docs, of:

- **Dates** (`2026-11-25`, `Nov 25`): history goes in the build log or roadmap. A decision's attribution keeps its date ("the user's rule, Dec 1 2026"), so its date is not warned of.
- **Timings** (`16 ms`, `60 fps`): if measured, the build log; a budget may stay.
- **Names the code no longer has:** a code span that looks like one name in code (a capital past its first letter, an underscore, `::` or a call, and no spaces) whose parts are not names in the code folders. Warned once per span in a doc. A rule may name what a later branch builds, which is why these are warnings.

## Tests

`tools/test_docs_check.py` (`unittest`): each test builds a small repo in a temporary folder and checks one rule, for both a problem and a pass. Planted bugs run the tests with `-B` after deleting Python's `__pycache__` folder in `tools/`: a plant of the same size written in the same second looks unchanged to Python's bytecode cache.
