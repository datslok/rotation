# Testing

Covers: `tools/run_tests.py`, `tools/test_run_tests.py`, `tests/`

Every test is Python's `unittest`, so nothing outside numpy and matplotlib is needed (rule 12). How to write one: the `add-test` skill.

| Command | Does |
|---|---|
| `python -I tools/run_tests.py` | The whole suite: every `test_*.py` in `tests/`, `tools/` and `tools/hooks/`, then the docs check; `PASSED` or `FAILED` last, exit code 0 only if all passed |
| `nice -n 10 python -I -B tests/test_<topic>.py` | One test file while iterating |
| `python -I tools/test_run_tests.py` | The runner's own tests |

## Where tests live

- **`tests/`:** the physics: the shared package `rotation/` and the simulations' checks, one `test_<topic>.py` per topic. The brief's checks (`project.md`, "Checks") each become one here.
- **`tools/`, `tools/hooks/`:** each tool's tests beside it, `test_<tool>.py`.

A `test_*.py` file in these folders is run without being listed anywhere.

## How the runner works

- **Low priority first** (rule 11): Windows' below-normal class through `SetPriorityClass`, `nice 10` elsewhere. Everything it runs inherits it, so the commands hook lets it run without `nice`.
- **Each folder on its own:** `unittest` discovery with the folder as its own top level, as the tools' tests import the tool beside them. A folder that doesn't exist yet is skipped. The repo root goes on the path, so `tests/` imports the `rotation` package.
- **No bytecode caches** (`sys.dont_write_bytecode`): a planted bug of the same size written in the same second would look unchanged to them.
- **The docs check last,** as the commit hook runs it, so a passing suite means a commit will pass too.
- **On stdout only:** PowerShell 5.1 wraps a program's stderr in error records, which clutter the log.

## Tests

`tools/test_run_tests.py`: small repos in temporary folders with a passing or failing test, checking that one failure fails the suite while the later folders still run, and that a missing folder is skipped.
