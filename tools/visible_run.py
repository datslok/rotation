"""Runs a Python script in a window of its own, so the user can watch it (docs/architecture/visible-runs.md).

    python -I tools/visible_run.py [--timeout SECONDS] SCRIPT [ARGUMENTS ...]

Claude's shell has no console on the user's screen, so a run it starts would be invisible. This opens one, below
normal priority and without taking the keyboard, and runs SCRIPT there on the project's own Python, with the progress
bar on (rotation/progress.py). The script's stdout goes to the window and to a log; its stderr, the bar, only to the
window. Afterwards this prints the log and exits with the script's code. A failed run's window stays open a minute.
Standard library only.
"""

import argparse
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
from rotation import progress  # noqa: E402

# Every run has a timeout (CLAUDE.md rule 11). Runs take seconds, minutes only when strictly needed
# (.claude/rules/working.md), so ten minutes is a ceiling, not a plan.
DEFAULT_TIMEOUT_SECONDS = 120.0
MOST_TIMEOUT_SECONDS = 600.0

# How long the window stays open after the run: briefly when it finished, a minute when it failed, so the user can
# read what went wrong. No key closes it early: someone typing elsewhere would close it by accident.
FINISHED_SECONDS = 3
FAILED_SECONDS = 60

# The outer process waits this much longer than the run's own timeout and the window's pause, then gives up.
WAIT_MARGIN_SECONDS = 15.0

# Windows' ShowWindow value for "show, but don't take the focus".
SHOW_WITHOUT_ACTIVATING = 4

WINDOW_TITLE = "Rotation run"


def project_python(root, platform):
    if platform == "win32":
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def child_command(python, script, arguments):
    return [str(python), "-I", "-X", "utf8", script, *arguments]


# The environment the script runs in: the window's variable turns the bar on, and unbuffered output shows each line
# as it comes rather than in blocks.
def child_environment(environ):
    environment = dict(environ)
    environment[progress.WINDOW_VARIABLE] = "1"
    environment["PYTHONUNBUFFERED"] = "1"
    return environment


# Runs the command, its stdout copied line by line to the console and the log, ending it past the timeout; its exit
# code. stderr goes where it's told: by default the window, which is where the bar belongs.
def run_child(command, environment, log_path, timeout_seconds, console, stderr=None):
    with open(log_path, "w", encoding="utf-8", newline="\n") as log:
        child = subprocess.Popen(command, env=environment, stdout=subprocess.PIPE, stderr=stderr,
                                 encoding="utf-8", errors="replace")
        timed_out = threading.Event()

        def end_it():
            timed_out.set()
            child.kill()

        timer = threading.Timer(timeout_seconds, end_it)
        timer.start()
        try:
            for line in child.stdout:
                console.write(line)
                console.flush()
                log.write(line)
            code = child.wait()
        finally:
            timer.cancel()
        if timed_out.is_set():
            message = f"timed out after {timeout_seconds:g} s: the run was ended\n"
            console.write(message)
            log.write(message)
            return code if code != 0 else 1
        return code


def outcome_message(code, seconds_open):
    if code == 0:
        return f"Run finished. This window closes in {seconds_open} s."
    return f"Run FAILED (exit code {code}). Close this window, or it closes by itself in {seconds_open} s."


# How the window is opened: a console of its own, below normal priority (which the script inherits), shown without
# taking the focus.
def window_options():
    flags = subprocess.CREATE_NEW_CONSOLE | subprocess.BELOW_NORMAL_PRIORITY_CLASS
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = SHOW_WITHOUT_ACTIVATING
    return flags, startup


# Inside the window: runs the script, writes its exit code beside the log, and keeps the window open a moment.
def run_in_window(arguments):
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetConsoleTitleW(f"{WINDOW_TITLE}: {arguments.script}")
    print(f"== {arguments.script} {' '.join(arguments.arguments)}", flush=True)
    command = child_command(project_python(REPO_ROOT, sys.platform), arguments.script, arguments.arguments)
    started = time.monotonic()
    code = run_child(command, child_environment(os.environ), arguments.log, arguments.timeout, sys.stdout)
    Path(f"{arguments.log}.code").write_text(str(code), encoding="utf-8")
    seconds_open = FINISHED_SECONDS if code == 0 else FAILED_SECONDS
    print(f"\n{time.monotonic() - started:.1f} s. {outcome_message(code, seconds_open)}", flush=True)
    time.sleep(seconds_open)
    return code


# Outside: opens the window running this file with --in-window, waits, prints the log and returns the script's code.
def run_outside(arguments):
    if sys.platform != "win32":
        print("The window is Windows only; running here instead.", flush=True)
        return run_child(child_command(project_python(REPO_ROOT, sys.platform), arguments.script,
                                       arguments.arguments), child_environment(os.environ), os.devnull,
                         arguments.timeout, sys.stdout)
    folder = tempfile.mkdtemp(prefix="rotation_run_")
    log = Path(folder) / "run.log"
    command = [sys.executable, "-I", str(Path(__file__).resolve()), "--in-window", "--log", str(log),
               "--timeout", str(arguments.timeout), arguments.script, *arguments.arguments]
    flags, startup = window_options()
    window = subprocess.Popen(command, creationflags=flags, startupinfo=startup, cwd=os.getcwd())
    try:
        window.wait(arguments.timeout + FAILED_SECONDS + WAIT_MARGIN_SECONDS)
    except subprocess.TimeoutExpired:
        window.kill()
    if log.exists():
        print(log.read_text(encoding="utf-8"), end="", flush=True)
    code_file = Path(f"{log}.code")
    if not code_file.exists():
        print("The window was closed before the run finished.", flush=True)
        return 1
    return int(code_file.read_text(encoding="utf-8"))


def parse(argv):
    parser = argparse.ArgumentParser(description="Run a Python script in a window of its own.")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SECONDS,
                        help=f"seconds before the run is ended (at most {MOST_TIMEOUT_SECONDS:g})")
    parser.add_argument("--in-window", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--log", help=argparse.SUPPRESS)
    parser.add_argument("script")
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    arguments = parser.parse_args(argv)
    arguments.timeout = min(arguments.timeout, MOST_TIMEOUT_SECONDS)
    return arguments


def main(argv):
    arguments = parse(argv)
    if arguments.in_window:
        return run_in_window(arguments)
    return run_outside(arguments)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
