# Visible runs

Covers: `tools/visible_run.py`, `tools/test_visible_run.py`, `rotation/progress.py`, `rotation/__init__.py`, `tests/test_progress.py`

Claude's shell has no console on the user's screen, so a run it starts is invisible until it ends. This opens a window of its own for a run, with a progress bar, so the user can watch it (the user's wish, Dec 6 2026, after a scratch check ran minutes with nothing to see). Ported in spirit from Caracal's visible tests script, in Python rather than PowerShell.

| Command | Does |
|---|---|
| `python -I tools/visible_run.py tools/run_tests.py` | The whole suite in a window, a bar line per test |
| `python -I tools/visible_run.py [--timeout S] sims/<file>.py [args]` | A simulation, or any script (a scratch check by its full path), in a window |
| `python -I tools/test_visible_run.py` | The launcher's tests |

## What the window shows

```
[#######-----------------------]  25%  10/40  ~15 s left  t = 2.5 / 10
```

- **The bar** (`rotation/progress.py`): done against total, percent, the time left if the rest goes as fast as what's done, and a label: the test's name, or the simulation's time.
- **How often:** a line at most once a second, and always the last, so the bar ends full. The suite asks for every line, one per test, so the window scrolls as Caracal's does.
- **Only in the window:** `tools/visible_run.py` sets `ROTATION_WINDOW=1` for the script it runs. Elsewhere `report_progress` shows nothing, so Claude's own runs print what they always did.
- **On stderr:** the bar goes to the window only. The script's stdout, its results, goes to the window and to a log, which Claude reads afterwards without the bar's lines.

## How the launcher works

- **Two processes:** the one Claude starts opens a console of its own running the same file with `--in-window`, then waits. Inside, the script runs on the project's Python (`.venv`), isolated (`-I`), in UTF-8, unbuffered so lines show as they come.
- **Below normal priority** (rule 11): the window is opened with Windows' below-normal class, which the script inherits. So the hook needn't see a `nice`: it judges the script Python runs, and `tools/visible_run.py` is not a simulation.
- **Without the keyboard:** the window is shown without taking the focus, so someone typing elsewhere keeps typing there.
- **A timeout on every run** (rule 11): `--timeout`, by default 120 s, at most 600 s. Past it the script is ended and the log says so. The outer process gives up a little after the timeout and the window's pause.
- **After the run:** the window stays 3 s when it finished, 60 s when it failed, so the failure can be read. No key closes it early. The outer process prints the log and exits with the script's code. A window closed before the end leaves no code, and that is reported as a failure.
- **Not Windows:** the script runs in Claude's shell instead, the bar off.
- **The full path to Python:** Windows can't start a program from a relative path written with forward slashes (`.venv/Scripts/python.exe` is "not found"), so the launcher always builds the full one.

## Tests

- `tests/test_progress.py`: the bar's text, the time left, once a second with the last always shown (a hand-set clock), nothing outside a window.
- `tools/test_visible_run.py`: what runs inside the window, without opening one, as a test would flash windows on the user's screen. Results reach the window and the log while stderr stays out of the log; the exit code comes back; a run past its timeout is ended; the window's flags.
- `tools/test_run_tests.py`: the suite's bar line per test, counting every folder's tests together.
- Plants caught (Dec 6 2026): the once-a-second test reversed, the last line not forced, the time left from the total, the window variable read loosely, the counter not advancing, the final line dropped, the timeout's note or the console copy dropped, the priority flag dropped, buffered output.
