"""The progress bar a run shows in its window (docs/architecture/visible-runs.md).

    [#######-----------------------]  25%  10/40  ~15 s left  t = 2.5 / 10

Shown only inside the window tools/visible_run.py opens, and on stderr, so a run's results on stdout stay clean for
its log. Outside the window nothing is shown: Claude's own runs print what they always did.
Standard library only, so the tools can use it on plain Python.
"""

import os
import sys
import time

# Set to "1" by tools/visible_run.py for the script it runs.
WINDOW_VARIABLE = "ROTATION_WINDOW"

BAR_WIDTH = 30

# A simulation reports every step; a line a second is enough to watch.
PRINT_INTERVAL_SECONDS = 1.0

# Under a minute and a half, the time left reads in seconds; past it, in minutes.
MINUTES_FROM_SECONDS = 90.0


def in_window(environ):
    return environ.get(WINDOW_VARIABLE) == "1"


# Seconds the rest will take if it goes as fast as what's done so far; None before anything is done.
def time_left(done, total, elapsed_seconds):
    if done <= 0:
        return None
    return elapsed_seconds * (total - done) / done


def format_time_left(seconds):
    if seconds is None:
        return ""
    if seconds < 1.0:
        return "<1 s left"
    if seconds < MINUTES_FROM_SECONDS:
        return f"~{round(seconds)} s left"
    return f"~{round(seconds / 60.0)} min left"


def format_bar(done, total, elapsed_seconds, label):
    fraction = done / total if total > 0 else 1.0
    filled = int(fraction * BAR_WIDTH)
    parts = [f"[{'#' * filled}{'-' * (BAR_WIDTH - filled)}] {int(fraction * 100):3d}%", f"{done}/{total}"]
    left = format_time_left(time_left(done, total, elapsed_seconds))
    if left:
        parts.append(left)
    parts.append(label)
    return "  ".join(parts)


# A run's progress: what it counts to, when it started, when a line was last shown. A plain dict, so it ports as a
# record. interval 0 shows every report (the suite, a line per test).
def start_progress(total, environ=os.environ, stream=sys.stderr, clock=time.monotonic,
                   interval=PRINT_INTERVAL_SECONDS):
    return {"total": total, "shown": in_window(environ), "stream": stream, "clock": clock, "interval": interval,
            "started": clock(), "last_shown": None}


# Shows a line if the run is in a window and a line is due: the first, the last, or one a second apart.
def report_progress(run, done, label):
    if not run["shown"]:
        return
    now = run["clock"]()
    finished = done >= run["total"]
    due = run["last_shown"] is None or now - run["last_shown"] >= run["interval"]
    if not (finished or due):
        return
    run["last_shown"] = now
    print(format_bar(done, run["total"], now - run["started"], label), file=run["stream"], flush=True)
