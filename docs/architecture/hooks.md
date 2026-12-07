# Claude Code hooks

Covers: `tools/hooks/`, `.claude/settings.json`

Scripts Claude Code runs around Claude's own tool calls, so the hard rules in `CLAUDE.md` that a script can check are checked instead of remembered. They run only while Claude works. Ported from Caracal's, without its C++ checks (forbidden compiler flags, clang-format, the caracal run tag); git's own hooks, which guard the user's commits too, are in `docs/architecture/personal-check.md`.

| Command | Does |
|---|---|
| `python -I tools/hooks/claude_hooks.py commands` | The one check, the hook event as JSON on stdin; Claude Code runs it before every Bash and PowerShell call, as `.claude/settings.json` registers it |
| `python -I tools/hooks/test_claude_hooks.py` | The hooks' tests |

## How a check answers

- **Block:** exit code 2 with the reason on stderr. Claude Code cancels the whole call, so no part of a chained command ran, and shows the reason to Claude.
- **Ask:** a PreToolUse permission question (`permissionDecision` `ask`) shown to the user, who decides.
- **Remind:** text for Claude (`additionalContext`) and the user (`systemMessage`); the call goes ahead.
- **Pass:** exit code 0, nothing printed.

The event is read as UTF-8 with an optional byte-order mark, which a PowerShell pipe puts first. A check that crashed would let the call through, so the tests feed it one.

## What it checks

**Low priority** (rule 11): a Python run of a script in `sims/` or `tests/`, or of `-m unittest`, is blocked unless `nice` runs it, so the user's calls and games keep the CPU. The suite's runner, `tools/run_tests.py`, lowers its own priority, so it passes bare. The script is read from the command's text past Python's own options, so a quoted path counts; code given with `-c` is heavy when it names a simulation or test folder.

**Scratch runs** (the user's choice, Dec 7 2026): the project's Python (`.venv/`) running a script outside the repo's code folders, `-c` code or a script on stdin is blocked, unless `timeout` gives it at most 10 seconds. Anything longer goes through `tools/visible_run.py`, which the user can watch. Plain `python` passes, as it has no numpy to compute with, and so do modules (`-m pip`).

**The branch flow** (rule 8): on `main`, every commit is blocked except the one finishing a merge (`MERGE_HEAD` exists), docs-only ones too. A merge into `main` needs `--no-ff`; `--abort`, `--continue` and `--quit` pass. The branch is read before the command runs, so a branch made in the same command (`git checkout -b`, `git switch -c`, their capital and long forms) counts for the commands after it only through a chain of `&&`: after `;`, a line break or `||`, the commit runs even when making the branch failed, so it counts as on `main`. The refusal says so.

**The roadmap line** (rule 2, and Docs in `CLAUDE.md`): on a feature branch, a commit changing code (`rotation/`, `sims/`, `tests/`, `tools/`) must change `ROADMAP.md` too, ticking or rewriting its step's line. Docs-only commits and merge commits pass, and so does a commit after `sed -i … ROADMAP.md` joined to it by `&&`, as the hook runs before the line edits the file.

**Heredocs:** a heredoc whose body holds a backslash is blocked. In Caracal the Bash tool turned an escaped line break in one into a real one, again and again; the refusal says to write the script with Write, or change the file with Edit.

**Backups:** a `cp`, `copy` or `Copy-Item` whose last word, the destination, is /tmp, C:/tmp or a path starting `..` is blocked; backups go in the session's scratchpad.

**Slow runs** (the user's go, Dec 7 2026): a Python run of a script named in `SLOW_SCRIPTS` asks the user, in the visible window too: `script_run` reads past `tools/visible_run.py` and its options to the script it opens. The list holds simulations of more than about two minutes, each added when it arrives; so far `sims/05_slow_and_fast.py`.

## Before a commit

Two reminders, never blocks: a number retuned on purpose vanishes too, and most commits (fixes, tuning) change nothing a doc describes. Changes are measured against `HEAD`, new files included, since `git add -A && git commit` stages in the same command.

- **Vanished facts** (`.claude/rules/docs.md`, "Compact, never lose meaning"): each fact a changed doc had at `HEAD` that no doc has now, by the doc it was in, at most 30. Facts are backticked names, link targets, and numbers that say something: a decimal, two digits or more, or a unit. A current doc's fact (`is_current_doc` in the docs check) is kept only by a current doc. The roadmap's, build log's, theory's and research's facts may move anywhere.
- **Docs reminder:** changed code whose architecture file did not change, by that file. Its file is the one with the longest covering `Covers:` prefix (`covering_docs` in the docs check); code no line claims is named too, so it gets a home.

## Reading a command line

A check sees each program a line runs, never text that only names one. Heredoc bodies are dropped. Quoted text is masked while the line is split at `;`, `|`, `&&`, `||` and line breaks, so a `;` in a commit message starts no command. Each command remembers whether `&&` joined it to the one before. Each command's program is its first word after PowerShell's `&`, bash's `VAR=value` and the wrappers `timeout 600` (its seconds are kept) and `nice -n 10` (which marks it low priority), by bare name (`C:\x\Python.EXE` is `python`).

## Cost

One Python start per shell command, a fraction of a second, growing with the command's length. Only a commit does more: a few git calls and one read of every doc, since a fact may have moved to any of them.

## Tests

`tools/hooks/test_claude_hooks.py` (`unittest`): each check's logic as functions fed made-up commands, and the script run end to end as Claude Code runs it. Planted bugs run with `-B` after deleting Python's `__pycache__` folder in `tools/hooks/`.
