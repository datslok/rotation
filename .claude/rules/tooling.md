---
paths:
  - "**"
---

# Tooling on this Windows PC

Each of these cost a failed run or lost work in one of the user's projects (Oct-Dec 2026, from ClowderOS and Caracal).

- **Edit files with Edit and Write,** never Python or `sed` fed through a shell heredoc: backslash escapes arrive changed (a backslash-n became a real line break), so a replacement matches nothing or the file is damaged; a hook blocks a heredoc holding a backslash. Scripts (planted bugs, bulk edits) are written with Write to the scratchpad, then run.
- **A backslash-u escape in Write or Edit text arrives as the real character;** check such files afterwards. Greek letters in docs are fine as the characters themselves.
- **Line endings and encoding:** open files in Python with `encoding="utf-8"` (the machine's default is cp1252), and `newline=""` when the endings matter; `sed -i` can flip them. PowerShell's `Set-Content -Encoding utf8` writes a BOM; append from Bash.
- **PowerShell 5.1:** no `&&` (use `; if ($?) { … }`), no backticks in double-quoted strings, here-strings split for `git commit` (use `-F`). Never `cmd /c` inside a `powershell -File` script.
- **Python:** always `-I` (isolated: no stray json.py beside a script gets imported). `-I` also hides the user's own site-packages, where this PC's numpy lives, so anything importing numpy or matplotlib runs on `.venv/Scripts/python`; the tools stay on plain `python`. Planting a bug in Python: delete `__pycache__` and run with `-B`, or a same-size plant written in the same second looks unchanged.
- **Starting a program from Python:** give `subprocess` a full path or backslashes; a relative path with forward slashes (`.venv/Scripts/python.exe`) is "not found" by Windows.
- **Matplotlib off screen:** set the `Agg` backend before importing `pyplot`; `plt.show()` opens a window that blocks the run until closed. ffmpeg is found on `PATH`; without it, animations fall back to `.gif` through Pillow, which matplotlib brings.
- **Low priority:** in Bash, `nice -n 10 .venv/Scripts/python -I sims/…`; the hook blocks a simulation or test at normal priority. The suite's runner lowers its own.
- **Long runs:** a timeout on every run (`timeout 600` in Bash); a run that may pass two minutes goes in the background, and the docs are written meanwhile.
- **Hooks:** the Bash hook runs before a command, so a branch made in it counts for a commit only when joined by `&&` (`git switch -c x && git commit`).
- **On a commit older than the hook script** (the first one, the brief alone), Python exits 2 for the missing file and every shell call is blocked: Write a one-line stub at its path, and remove it in the same command that leaves (`rm … && git switch main`).
- **Git:** merging a branch that untracks a file deletes the working copy; no `rm` on a path built from shell variables.
