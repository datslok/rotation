"""Checks Claude Code runs around Claude's tool calls, so CLAUDE.md's hard rules a script can check are checked.

Registered in .claude/settings.json; how each works: docs/architecture/hooks.md; tested by
tools/hooks/test_claude_hooks.py. Ported from Caracal's, without its C++ checks.
Usage: python -I tools/hooks/claude_hooks.py <check>, with the hook event as JSON on stdin.
Exit code 2 blocks the call and shows stderr to Claude; asking the user or reminding Claude is JSON on stdout.
"""

import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

# The docs check's Covers: lines and its notion of a current doc: one home for each (CLAUDE.md rule 7).
sys.path.insert(0, str(REPO_ROOT / "tools"))
import docs_check  # noqa: E402

# A doc's facts a script can see (.claude/rules/docs.md, "Compact, never lose meaning"): backticked names, links, and
# numbers that say something (a decimal, two digits or more, or a unit), each with its unit. Bare one-digit numbers
# are left out: they are in every doc, so one vanishing says nothing.
BACKTICKED = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)|https?://[^\s)>\]]+")
NUMBER = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s?(%|[kKMG]?B\b|ms\b|us\b|min\b|s\b|Hz\b|px\b|fps\b|pt\b|em\b)?")

# The most vanished facts or uncovered paths a reminder names, so a big rewrite stays readable.
MOST_NAMED = 30

# Python, by the names a command line may call it.
PYTHONS = {"python", "python3", "py"}

# What runs at low priority (CLAUDE.md rule 11): a Python run of a simulation or of tests, so the user's calls and
# games keep the CPU. The suite's runner lowers its own priority, so it needs no nice.
HEAVY_FOLDERS = ("sims/", "tests/")
HEAVY_MODULES = ("unittest",)
SELF_LOWERING = ("tools/run_tests.py",)

# A scratch script's timeout may be this long outside the visible window: the user wants to see anything longer than a
# few seconds (.claude/rules/working.md).
MOST_UNSEEN_SECONDS = 10.0
# What timeout's units are worth in seconds; a bare number is seconds.
TIMEOUT_UNITS = {"": 1.0, "s": 1.0, "m": 60.0, "h": 3600.0, "d": 86400.0}

# Simulations that take more than about two minutes: the user is asked first. Each is added when it arrives.
SLOW_SCRIPTS = ("sims/05_slow_and_fast.py",)

# What opens the visible window and runs the script named after it there.
WINDOW_RUNNER = "tools/visible_run.py"

# A heredoc's body (the text a script feeds a program), from its << line to its closing word.
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\1\s*(\n|$)", re.DOTALL)

# Quoted text: a message, a string or a quoted path.
QUOTED = re.compile(r"\"[^\"]*\"|'[^']*'")

# Where one command ends and the next starts; captured, since && (the next runs only if this one succeeded) matters.
COMMAND_BREAK = re.compile(r"(&&|\|\||[;|\n])")

# git's ways to make a branch and switch to it, by subcommand: the branch's name is the word after the option.
MAKES_BRANCH = {"checkout": {"-b", "-B"}, "switch": {"-c", "-C", "--create", "--force-create"}}

# Words before a command's program: PowerShell's call operator and bash's VAR=value.
BEFORE_PROGRAM = re.compile(r"^(&|\w+=\S*)$")

# git options that take the next word as their value.
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree"}


# One program a command line runs. words: its words with quoted text emptied, so a quoted message says nothing about
# what runs; text: its original text, quotes included; after_success: joined to the command before by &&, so it runs
# only if that one succeeded.
@dataclass
class Command:
    program: str
    words: list
    text: str
    after_success: bool = False
    # Run through nice, below normal priority.
    low_priority: bool = False
    # The seconds timeout gives it, or None without one.
    timeout_seconds: float | None = None


# The programs a command line runs, heredoc bodies left out. Quoted text is masked while splitting, so a ; inside a
# commit message does not start a command.
def commands_run(command_line):
    quoted = []

    def mask(match):
        quoted.append(match.group(0))
        return f"\x00{len(quoted) - 1}\x00"

    def unmask(text):
        return re.sub(r"\x00(\d+)\x00", lambda match: quoted[int(match.group(1))], text)

    masked_line = QUOTED.sub(mask, HEREDOC.sub("\n", command_line))
    commands = []
    # split with a captured break alternates parts and breaks: part, break, part, ...
    pieces = COMMAND_BREAK.split(masked_line)
    for index in range(0, len(pieces), 2):
        part = pieces[index]
        masked_words = part.split()
        while masked_words and BEFORE_PROGRAM.match(masked_words[0]):
            masked_words.pop(0)
        low_priority, timeout_seconds = strip_wrappers(masked_words)
        if not masked_words:
            continue
        # The program's name from its original word: a quoted path names a program, not a message.
        words = [re.sub(r"\x00\d+\x00", '""', word) for word in masked_words]
        after_success = index > 0 and pieces[index - 1] == "&&"
        commands.append(Command(program=program_name(unmask(masked_words[0])), words=words, text=unmask(part).strip(),
                                after_success=after_success, low_priority=low_priority,
                                timeout_seconds=timeout_seconds))
    return commands


# Takes `timeout 600` and `nice -n 10` off the front of a command's words, so the program they run is its program;
# whether a nice was among them, and the timeout's seconds (None without one).
def strip_wrappers(words):
    low_priority = False
    timeout_seconds = None
    while words:
        wrapper = program_name(words[0])
        if wrapper == "timeout":
            words.pop(0)
            while words and words[0].startswith("-"):
                words.pop(0)
            if words:
                timeout_seconds = duration_seconds(words.pop(0))
        elif wrapper == "nice":
            low_priority = True
            words.pop(0)
            if words and words[0] == "-n":
                del words[:2]
            elif words and re.fullmatch(r"-\d+", words[0]):
                words.pop(0)
        else:
            break
    return low_priority, timeout_seconds


# A timeout's duration in seconds ("10", "5s", "2m"), or None when it isn't written out (a shell variable).
def duration_seconds(word):
    match = re.fullmatch(r"(\d+(?:\.\d+)?)([smhd]?)", word)
    return float(match.group(1)) * TIMEOUT_UNITS[match.group(2)] if match else None


# A program's bare name, lower case: "C:\x\Python.EXE" and /usr/bin/python3 become python and python3.
def program_name(word):
    name = word.strip("\"'").replace("\\", "/").rsplit("/", 1)[-1].lower()
    return name[:-4] if name.endswith(".exe") else name


# The script or module a Python command runs ("sims/02_rod.py", "-m unittest"), as written, or None. Python's own
# options (-I, -B, -u) come before it; code given with -c counts as its target, so code running a simulation is
# heavy too. Read from the text, not the words: a script's path may be quoted.
def python_target(command):
    if command.program not in PYTHONS:
        return None
    # The words after Python's own, past any wrapper (timeout 600, nice -n 10) the text still holds.
    text_words = command.text.split()
    # A quoted path with spaces splits apart, so Python's word may not be found: read from the start then.
    start = next((index for index, word in enumerate(text_words) if program_name(word) == command.program), 0)
    words = text_words[start + 1:]
    for index, word in enumerate(words):
        if word == "-m":
            return f"-m {words[index + 1]}" if index + 1 < len(words) else None
        if not word.startswith("-"):
            return word.strip("\"'").replace("\\", "/")
    return None


# Whether a command runs a simulation or tests, which take every core they can get.
def is_heavy(command):
    target = python_target(command)
    if target is None or target.endswith(SELF_LOWERING):
        return False
    if target.startswith("-m "):
        return target[3:] in HEAVY_MODULES
    return any(folder in target for folder in HEAVY_FOLDERS)


# Why a command line must not run, or None: a simulation or tests at normal priority, which takes the CPU from the
# user's calls and games (CLAUDE.md rule 11). The suite's runner lowers its own priority.
def normal_priority_run(command_line):
    for command in commands_run(command_line):
        if is_heavy(command) and not command.low_priority:
            return (f"Simulations and tests run at low priority (CLAUDE.md rule 11): in Bash, "
                    f"'nice -n 10 {command.text}'; the whole suite through tools/run_tests.py, which lowers its own.")
    return None


# Whether a command runs the project's own Python on something that isn't the repo's: a script elsewhere, code given
# with -c, or a script on stdin. Modules (-m pip) are tools, not checks.
def is_scratch_run(command):
    words = command.text.replace("\\", "/").split()
    if command.program not in PYTHONS or "--version" in words:
        return False
    if not any(".venv/" in word and program_name(word) == command.program for word in words):
        return False
    target = python_target(command)
    if target is None or "-c" in words:
        return True
    in_repo = target.removeprefix(f"{REPO_ROOT.as_posix()}/").removeprefix("./")
    return not target.startswith("-m ") and in_repo.split("/", 1)[0] not in docs_check.COVERED_FOLDERS


# Why a command line must not run, or None: a scratch script that may run past a few seconds where the user can't see
# it. A short timeout proves it won't.
def unseen_scratch_run(command_line):
    for command in commands_run(command_line):
        short = command.timeout_seconds is not None and command.timeout_seconds <= MOST_UNSEEN_SECONDS
        if is_scratch_run(command) and not short:
            return (f"A scratch script on the project's Python runs where the user can see it: 'python -I "
                    f"tools/visible_run.py --timeout SECONDS SCRIPT'. If it takes only a few seconds, put 'timeout "
                    f"{MOST_UNSEEN_SECONDS:g} nice -n 10' in front instead.")
    return None


# Why a command line must not run, or None: a heredoc whose body holds a backslash. The Bash tool turns \n in a
# heredoc's body into a real line break, which broke escapes in the user's other projects (docs/MISTAKES.md).
def heredoc_backslash(command_line):
    for match in HEREDOC.finditer(command_line):
        if "\\" in match.group(0).split("\n", 1)[1]:
            return ("This heredoc's body holds a backslash, which the Bash tool may turn into something else (\\n into "
                    "a line break): write the script to a file with Write, or change the file with Edit.")
    return None


# Why a command line must not run, or None: a copy whose destination, its last word, is /tmp or above the repo.
# Backups go in the session's scratchpad (docs/MISTAKES.md).
def backup_outside(command_line):
    for command in commands_run(command_line):
        if command.program not in ("cp", "copy", "copy-item") or len(command.words) < 3:
            continue
        destination = command.words[-1].strip("\"'").replace("\\", "/").lower()
        if re.match(r"(/tmp|[a-z]:/tmp)(/|$)", destination) or re.match(r"\.\.(/|$)", destination):
            return ("Backups go in the scratchpad (the system prompt names it), never /tmp or above the repo: "
                    "copy there, or plant and undo the bug with Edit.")
    return None


# The script a command ends up running: the visible window's own script when it opens one, else Python's target.
def script_run(command):
    target = python_target(command)
    if target is None or not target.endswith(WINDOW_RUNNER):
        return target
    words = [word.strip("\"'") for word in command.text.replace("\\", "/").split()]
    after = iter(words[words.index(target) + 1:])
    for word in after:
        if word == "--timeout":
            next(after, None)
        elif not word.startswith("-"):
            return word
    return None


# Why a command line needs the user's go first, or None for a routine one.
def slow_run(command_line):
    for command in commands_run(command_line):
        script = script_run(command)
        if script is not None and script.endswith(SLOW_SCRIPTS):
            return f"'{command.text}' is a slow run, more than about two minutes: is now a good time?"
    return None


# git's subcommand (commit, merge) and the words after it, or None when the command is not git.
def git_subcommand(command):
    if command.program != "git":
        return None
    words = command.words[1:]
    while words and words[0].startswith("-"):
        words = words[2:] if words[0] in GIT_OPTIONS_WITH_VALUE else words[1:]
    return (words[0], words[1:]) if words else None


# The git subcommands a command line runs, with their words.
def git_subcommands(command_line):
    found = [git_subcommand(command) for command in commands_run(command_line)]
    return [subcommand for subcommand in found if subcommand is not None]


# The branch a command makes and switches to (git switch -c x), or None.
def made_branch(command):
    subcommand = git_subcommand(command)
    if subcommand is None or subcommand[0] not in MAKES_BRANCH:
        return None
    name, words = subcommand
    for index, word in enumerate(words[:-1]):
        if word in MAKES_BRANCH[name]:
            return words[index + 1]
    return None


# Each git subcommand a line runs, with its words and the branch it runs on. The hook runs before the line, so it
# reads branch, the one checked out now; a branch made earlier in the line counts only through a chain of &&, which
# stops if making it failed.
def git_subcommands_on_branches(command_line, branch):
    found = []
    made = None
    for command in commands_run(command_line):
        if not command.after_success:
            made = None
        subcommand = git_subcommand(command)
        if subcommand is not None:
            found.append((*subcommand, made or branch))
        made = made_branch(command) or made
    return found


# The branch a line's first commit runs on; branch, the one checked out now, when it makes none.
def commit_branch(command_line, branch):
    for name, _, on_branch in git_subcommands_on_branches(command_line, branch):
        if name == "commit":
            return on_branch
    return branch


# Why git commands break the branch flow (CLAUDE.md rule 8), or None. On main, the only commit is the one finishing
# a merge (after resolving conflicts); merges keep the branch in the history with --no-ff.
def main_branch_problem(command_line, branch, merging):
    for name, words, on_branch in git_subcommands_on_branches(command_line, branch):
        if on_branch != "main":
            continue
        if name == "commit" and not merging:
            return ("Committing straight onto main: make a feature branch, commit there, merge with --no-ff (rule 8). "
                    "In one command, join them with && (git switch -c x && git commit), so the hook sees the branch.")
        stops_a_merge = any(word in ("--abort", "--continue", "--quit") for word in words)
        if name == "merge" and "--no-ff" not in words and not stops_a_merge:
            return "Merges into main use --no-ff, so the branch stays visible in the history (CLAUDE.md rule 8)."
    return None


# Whether `sed -i` edits ROADMAP.md before the line's first commit, joined to it by a chain of &&: the hook runs before
# the line, so the edit isn't on disk yet. The file is a word of the command, never quoted text.
def roadmap_edited_before_commit(command_line):
    edited = False
    for command in commands_run(command_line):
        if not command.after_success:
            edited = False
        subcommand = git_subcommand(command)
        if subcommand is not None and subcommand[0] == "commit":
            return edited
        if command.program == "sed" and "-i" in command.words and "ROADMAP.md" in command.words:
            edited = True
    return False


# Why a commit on a feature branch skips the roadmap, or None. Each step's commit ticks or rewrites its line, and new
# work goes on the roadmap before its code (CLAUDE.md rule 2), so code changed without ROADMAP.md is blocked. Merges
# bring commits that passed already; main has its own check (main_branch_problem).
def roadmap_problem(changed, branch, merging, roadmap_edited=False):
    if branch == "main" or merging or roadmap_edited or "ROADMAP.md" in changed:
        return None
    code = [path for path in changed if is_described_code(path, ())]
    if not code:
        return None
    return (f"This commit changes code ({', '.join(code[:MOST_NAMED])}) but not ROADMAP.md: tick or rewrite the "
            "step's line, or list the piece it finishes under its step first (CLAUDE.md rule 2 and Docs).")


# Runs git in the repo and returns its output, or "" when git fails.
def git(*arguments):
    # UTF-8 as the docs are, not the Windows code page.
    result = subprocess.run(["git", "-C", str(REPO_ROOT), *arguments], capture_output=True, encoding="utf-8",
                            errors="replace")
    return result.stdout.strip() if result.returncode == 0 else ""


# Blocks the call: Claude Code shows stderr to Claude when the exit code is 2.
def block(reason):
    print(reason, file=sys.stderr)
    sys.exit(2)


# Asks the user before a PreToolUse call runs, with the reason shown in the permission question.
def ask(reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                             "permissionDecisionReason": reason}}))


# Tells Claude something before a PreToolUse call runs, and shows it to the user too; never blocks.
def remind(text):
    print(json.dumps({"systemMessage": text,
                      "hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text}}))


# The facts in a doc's text (BACKTICKED, LINK, NUMBER), each once, in the order first met; code blocks count too.
def doc_facts(text):
    facts = {}
    for match in BACKTICKED.finditer(text):
        facts.setdefault("`" + match.group(1) + "`", None)
    for match in LINK.finditer(text):
        # A bare URL ends before its sentence's punctuation.
        facts.setdefault(match.group(1) or match.group(0).rstrip(".,;:"), None)
    for match in NUMBER.finditer(BACKTICKED.sub(" ", text)):
        number, unit = match.group(1), match.group(2) or ""
        if unit or "." in number or len(number) >= 2:
            facts.setdefault(number + (" " + unit if unit else ""), None)
    return list(facts)


# What vanished: (path, fact) for each fact a changed doc had (old_docs: path to its last committed text) that no doc
# has now (new_docs: every doc's text now, by path). A fact moved to another doc, or kept in the same one, is not
# named. A current doc's fact is kept only by a current doc: the build log naming it does not stand in for its
# description dropped from an architecture file (moving one there on purpose is named, a cheap false alarm).
def vanished_facts(old_docs, new_docs):
    in_current = set()
    in_records = set()
    for path, text in new_docs.items():
        (in_current if docs_check.is_current_doc(path) else in_records).update(doc_facts(text))
    vanished = []
    for path, text in old_docs.items():
        kept = in_current if docs_check.is_current_doc(path) else in_current | in_records
        vanished.extend((path, fact) for fact in doc_facts(text) if fact not in kept)
    return vanished


# The reminder for what vanished, or None when nothing did.
def vanished_reminder(vanished):
    if not vanished:
        return None
    named = "; ".join(f"{path}: {fact}" for path, fact in vanished[:MOST_NAMED])
    more = f" (and {len(vanished) - MOST_NAMED} more)" if len(vanished) > MOST_NAMED else ""
    return (f"Gone from every doc since HEAD: {named}{more}. Compact, never lose meaning: put back or move to its "
            f"home what still holds; tell the user what was dropped and why.")


# Whether a changed file is code an architecture file should describe: anything in a covered folder, the root code
# files, and anything a Covers: line claims (.claude/settings.json); never a doc.
def is_described_code(path, prefixes):
    if path.endswith(".md"):
        return False
    in_code_folder = path.split("/", 1)[0] in docs_check.COVERED_FOLDERS or path in docs_check.ROOT_CODE_FILES
    return in_code_folder or path.startswith(prefixes)


# The doc describing a path: the one with its longest covering prefix, or None.
def describing_doc(path, covering):
    prefixes = [prefix for prefix in covering if path.startswith(prefix)]
    return covering[max(prefixes, key=len)] if prefixes else None


# The reminder for changed code whose doc did not change (covering: prefix to doc), or None. A reminder, never a
# block: most commits (fixes, tuning) change nothing a doc describes.
def docs_reminder(changed, covering):
    stale = {}
    for path in changed:
        if not is_described_code(path, tuple(covering)):
            continue
        doc = describing_doc(path, covering)
        if doc not in changed:
            stale.setdefault(doc, []).append(path)
    if not stale:
        return None
    parts = []
    for doc, paths in stale.items():
        named = ", ".join(paths[:MOST_NAMED]) + (f" (and {len(paths) - MOST_NAMED} more)" if len(paths) > MOST_NAMED
                                                 else "")
        whose = f"{doc} did not" if doc else "no docs/architecture file's Covers: line claims it"
        parts.append(f"{named} changed; {whose}")
    return (f"Docs reminder: {'. '.join(parts)}. If behaviour changed, rewrite its section (do not append) and commit "
            f"that too.")


# The paths changed since HEAD, staged or not, and new files: `git add -A && git commit` stages in the same command.
def changed_paths():
    tracked = git("diff", "HEAD", "--name-only").splitlines()
    untracked = git("ls-files", "--others", "--exclude-standard").splitlines()
    return [line for line in tracked + untracked if line]


# Every doc's text now (tracked or new Markdown), by path from the repo's root; unreadable files left out.
def docs_now():
    docs = {}
    for path in git("ls-files", "--cached", "--others", "--exclude-standard", "*.md").splitlines():
        try:
            docs[path] = (REPO_ROOT / path).read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass
    return docs


# The changed docs' last committed text, by path (none on a first commit).
def docs_at_head():
    docs = {}
    for path in git("diff", "HEAD", "--name-only", "--", "*.md").splitlines():
        text = git("show", f"HEAD:{path}")
        if text:
            docs[path] = text
    return docs


# The reminders before a commit, joined, or None when there are none.
def commit_reminders():
    reminders = [vanished_reminder(vanished_facts(docs_at_head(), docs_now())),
                 docs_reminder(changed_paths(), docs_check.covering_docs(REPO_ROOT))]
    reminders = [reminder for reminder in reminders if reminder is not None]
    return " ".join(reminders) if reminders else None


# The commands check (PreToolUse, Bash and PowerShell): blocks unsafe heredocs and backups, runs at normal priority,
# scratch runs the user can't see and breaks of the branch flow; asks before slow runs; reminds of the docs before a
# commit.
def check_commands(event):
    command_line = event.get("tool_input", {}).get("command", "")
    problem = (heredoc_backslash(command_line) or backup_outside(command_line) or normal_priority_run(command_line)
               or unseen_scratch_run(command_line))
    subcommands = [name for name, _ in git_subcommands(command_line)]
    if problem is None and ("commit" in subcommands or "merge" in subcommands):
        branch = git("rev-parse", "--abbrev-ref", "HEAD")
        merging = git("rev-parse", "-q", "--verify", "MERGE_HEAD") != ""
        problem = main_branch_problem(command_line, branch, merging)
        if problem is None and "commit" in subcommands:
            problem = roadmap_problem(changed_paths(), commit_branch(command_line, branch), merging,
                                      roadmap_edited_before_commit(command_line))
    if problem is not None:
        block(problem)
    question = slow_run(command_line)
    if question is not None:
        ask(question)
    elif "commit" in subcommands:
        reminder = commit_reminders()
        if reminder is not None:
            remind(reminder)


CHECKS = {"commands": check_commands}


# The hook event Claude Code writes on stdin. utf-8-sig: a PowerShell pipe puts a byte-order mark first.
def read_event(stream):
    return json.loads(stream.read().decode("utf-8-sig") or "{}")


if __name__ == "__main__":
    CHECKS[sys.argv[1]](read_event(sys.stdin.buffer))
