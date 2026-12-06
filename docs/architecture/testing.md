# Testing

Covers: `tools/run_tests.py`, `tools/test_run_tests.py`, `tests/`, `requirements.txt`

Every test is Python's `unittest`, so nothing outside numpy and matplotlib is needed (rule 12). How to write one: the `add-test` skill.

| Command | Does |
|---|---|
| `.venv/Scripts/python -I tools/run_tests.py` | The whole suite: every `test_*.py` in `tests/`, `tools/` and `tools/hooks/`, then the docs check; `PASSED` or `FAILED` last, exit code 0 only if all passed |
| `python -I tools/visible_run.py tools/run_tests.py` | The same in a window on the user's screen, a bar line per test (`docs/architecture/visible-runs.md`) |
| `nice -n 10 .venv/Scripts/python -I -B tests/test_<topic>.py` | One test file while iterating |
| `python -I tools/test_run_tests.py` | The runner's own tests |

## The project's own Python

- **Why:** this PC's numpy sits in the user's own site-packages, which `-I` hides. A `.venv` in the repo, git-ignored, holds the exact versions in `requirements.txt`, so every run uses the same numpy (rule 10) and nothing is shared with other projects (the user's choice, Dec 6 2026).
- **Made once per clone:** `python -m venv .venv`, then `.venv/Scripts/python -m pip install -r requirements.txt`. On Linux and macOS the path is `.venv/bin/python`.
- **Who uses it:** the simulations, `tests/`, and the suite's runner, which runs `tests/` in its own process. The tools and git's hooks use only the standard library, so they run on plain `python` and work before the `.venv` exists.
- **The hooks see it as Python:** they go by the program's bare name, so `.venv/Scripts/python` is checked for low priority like `python`.
- **Upgrading** numpy or matplotlib is a change of the pinned line, which needs the user's go (rule 12).

## Where tests live

- **`tests/`:** the physics: the shared package `rotation/` and the simulations' checks, one `test_<topic>.py` per topic. The brief's checks (`project.md`, "Checks") each become one here.
- **`tools/`, `tools/hooks/`:** each tool's tests beside it, `test_<tool>.py`.

A `test_*.py` file in these folders is run without being listed anywhere.

## How the runner works

- **Low priority first** (rule 11): Windows' below-normal class through `SetPriorityClass`, `nice 10` elsewhere. Everything it runs inherits it, so the commands hook lets it run without `nice`.
- **Each folder on its own:** `unittest` discovery with the folder as its own top level, as the tools' tests import the tool beside them. A folder that doesn't exist yet is skipped. The repo root goes on the path, so `tests/` imports the `rotation` package.
- **No bytecode caches** (`sys.dont_write_bytecode`): a planted bug of the same size written in the same second would look unchanged to them.
- **The docs check last,** as the commit hook runs it, so a passing suite means a commit will pass too.
- **A bar line per test in the window:** in the window `tools/visible_run.py` opens, unittest's result shows a bar line on stderr as each test starts, counting every folder's tests together (`rotation/progress.py`). Elsewhere only unittest's dots.
- **Results on stdout:** PowerShell 5.1 wraps a program's stderr in error records, which clutter the log. Only the window's bar uses stderr, so it stays out of the log.

## Tests

`tools/test_run_tests.py`: small repos in temporary folders with a passing or failing test, checking that one failure fails the suite while the later folders still run, and that a missing folder is skipped.
