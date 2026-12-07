"""Tests of tools/hooks/claude_hooks.py, the checks Claude Code runs around Claude's tool calls.

Run from the repo root: python -I tools/hooks/test_claude_hooks.py (docs/architecture/hooks.md)
"""

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

HOOKS_FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(HOOKS_FOLDER))

import claude_hooks  # noqa: E402

SCRIPT = HOOKS_FOLDER / "claude_hooks.py"
REPO_ROOT = HOOKS_FOLDER.parents[1]


# Runs the hook script as Claude Code does: the check's name as argument, the event as JSON on stdin, the project's
# root in CLAUDE_PROJECT_DIR when given.
def run_hook(check, event, project=None):
    environment = dict(os.environ, CLAUDE_PROJECT_DIR=str(project)) if project is not None else None
    return subprocess.run([sys.executable, "-I", str(SCRIPT), check], input=json.dumps(event), capture_output=True,
                          text=True, encoding="utf-8", timeout=60, env=environment)


class ReadingTheEvent(unittest.TestCase):
    # PowerShell pipes put a byte-order mark before the JSON; a hook that crashed on it would let every call through.
    def test_byte_order_mark_is_skipped(self):
        event = {"tool_name": "Bash", "tool_input": {"command": "ls"}}
        stream = io.BytesIO(b"\xef\xbb\xbf" + json.dumps(event).encode("utf-8"))
        self.assertEqual(claude_hooks.read_event(stream), event)

    # Some events come with nothing on stdin.
    def test_empty_input_is_an_empty_event(self):
        self.assertEqual(claude_hooks.read_event(io.BytesIO(b"")), {})


class Answers(unittest.TestCase):
    # A block exits 2 with the reason on stderr, which Claude Code shows to Claude.
    def test_block_exits_2(self):
        with self.assertRaises(SystemExit) as stop:
            with unittest.mock.patch("sys.stderr", new_callable=io.StringIO) as stderr:
                claude_hooks.block("no")
        self.assertEqual((stop.exception.code, stderr.getvalue()), (2, "no\n"))

    # A question goes to the user through the permission JSON.
    def test_ask_is_a_permission_question(self):
        with unittest.mock.patch("sys.stdout", new_callable=io.StringIO) as stdout:
            claude_hooks.ask("slow")
        decision = json.loads(stdout.getvalue())["hookSpecificOutput"]
        self.assertEqual((decision["hookEventName"], decision["permissionDecision"],
                          decision["permissionDecisionReason"]), ("PreToolUse", "ask", "slow"))

    # A reminder reaches both Claude (additionalContext) and the user (systemMessage).
    def test_remind_reaches_both(self):
        with unittest.mock.patch("sys.stdout", new_callable=io.StringIO) as stdout:
            claude_hooks.remind("docs")
        answer = json.loads(stdout.getvalue())
        self.assertEqual((answer["systemMessage"], answer["hookSpecificOutput"]["additionalContext"]), ("docs", "docs"))


class SplittingCommands(unittest.TestCase):
    # Each program a line runs, by its bare name, after PowerShell's & and bash's VAR=value.
    def test_programs(self):
        line = ('$env:PYTHONHASHSEED = "0"; & "C:\\Python313\\python.exe" -I sims/02_rod.py '
                "&& MPLBACKEND=Agg python3 -m unittest | tail")
        self.assertEqual([command.program for command in claude_hooks.commands_run(line)],
                         ["$env:pythonhashseed", "python", "python3", "tail"])

    # A ; or | inside quotes is part of a message, not a break between commands; heredoc bodies run nothing.
    def test_quotes_and_heredocs(self):
        line = "git commit -m \"x; python sims/a.py | y\"\ncat > a.txt <<'EOF'\npython sims/a.py\nEOF\necho done"
        self.assertEqual([command.program for command in claude_hooks.commands_run(line)], ["git", "cat", "echo"])

    # timeout and nice run another program: the command is that program's, and nice marks it low priority.
    def test_wrappers(self):
        line = ("timeout 600 nice -n 10 python -I sims/02_rod.py && timeout 30 python -I sims/01_dumbbell.py"
                " && nice -10 python -m unittest")
        commands = claude_hooks.commands_run(line)
        self.assertEqual([command.program for command in commands], ["python", "python", "python"])
        self.assertEqual([command.low_priority for command in commands], [True, False, True])

    # Quoted text is emptied in the words but kept in the text.
    def test_quoted_text(self):
        command = claude_hooks.commands_run('git commit -m "a b" -q')[0]
        self.assertEqual(command.words, ["git", "commit", "-m", '""', "-q"])
        self.assertEqual(command.text, 'git commit -m "a b" -q')

    # The script or module a Python command runs, after Python's own options.
    def test_python_target(self):
        cases = {"python -I -B sims/02_rod.py --frames 10": "sims/02_rod.py", "py -m unittest discover": "-m unittest",
                 'python "tests\\test_lattice.py"': "tests/test_lattice.py", "python -I": None, "git status": None}
        for line, target in cases.items():
            self.assertEqual(claude_hooks.python_target(claude_hooks.commands_run(line)[0]), target, line)


class SlowRuns(unittest.TestCase):
    # Simulation 5 takes over three minutes, so it asks; the visible window, where it is run, doesn't hide it.
    def test_simulation_5_asks_in_the_window_too(self):
        for line in ["nice -n 10 python sims/05_slow_and_fast.py",
                     "python -I tools/visible_run.py sims/05_slow_and_fast.py",
                     "python -I tools/visible_run.py --timeout 400 sims/05_slow_and_fast.py",
                     "python -I tools/visible_run.py --timeout=400 sims/05_slow_and_fast.py",
                     "python -I tools\\visible_run.py --timeout 400 'sims\\05_slow_and_fast.py'"]:
            self.assertIsNotNone(claude_hooks.slow_run(line), line)

    # The window's other runs pass, and so does one that only hands a slow script's name to another script.
    def test_routine_runs_in_the_window_pass(self):
        for line in ["python -I tools/visible_run.py tools/run_tests.py", "python -I tools/visible_run.py --timeout 400",
                     "python -I tools/visible_run.py --timeout 300 sims/06_sideways.py",
                     "python -I tools/visible_run.py check.py sims/05_slow_and_fast.py"]:
            self.assertIsNone(claude_hooks.slow_run(line), line)

    # A listed script asks the user first, however it is run.
    def test_listed_scripts_ask(self):
        with unittest.mock.patch.object(claude_hooks, "SLOW_SCRIPTS", ("03_stiffness_sweep.py",)):
            for line in ["nice -n 10 python -I sims/03_stiffness_sweep.py", "timeout 900 py sims\\03_stiffness_sweep.py",
                         '& "C:\\Python313\\python.exe" sims/03_stiffness_sweep.py']:
                self.assertIsNotNone(claude_hooks.slow_run(line), line)

    # The routine runs, and text that only names a slow script, pass.
    def test_routine_passes(self):
        with unittest.mock.patch.object(claude_hooks, "SLOW_SCRIPTS", ("03_stiffness_sweep.py",)):
            for line in ["nice -n 10 python sims/02_rod.py", 'git commit -m "python sims/03_stiffness_sweep.py"',
                         "grep -rn 03_stiffness_sweep.py docs"]:
                self.assertIsNone(claude_hooks.slow_run(line), line)


class LowPriority(unittest.TestCase):
    # Simulations and tests run below normal priority, so the user's calls and games keep the CPU (rule 11).
    def test_low_priority_runs_pass(self):
        for line in ["nice -n 10 python -I sims/02_rod.py", "timeout 600 nice -n 10 python -m unittest discover",
                     "nice -n 10 python -I -B tests/test_lattice.py", "python -I tools/run_tests.py",
                     "nice -10 py sims\\01_dumbbell.py", "nice -n 10 .venv/Scripts/python -I sims/02_rod.py"]:
            self.assertIsNone(claude_hooks.normal_priority_run(line), line)

    # The same at normal priority is blocked, however Python is named or wrapped.
    def test_normal_priority_runs_are_blocked(self):
        for line in ["python -I sims/02_rod.py", "timeout 600 python sims/02_rod.py",
                     "export MPLBACKEND=Agg && python3 tests/test_lattice.py", "python -m unittest discover -s tests",
                     '& "C:\\Python313\\python.exe" sims\\01_dumbbell.py', ".venv/Scripts/python -I sims/02_rod.py",
                     ".venv\\Scripts\\python.exe -I -B tests/test_lattice.py",
                     "python -c \"exec(open('sims/02_rod.py').read())\""]:
            self.assertIsNotNone(claude_hooks.normal_priority_run(line), line)

    # Commands that only name a simulation, and the quick tools, run nothing heavy.
    def test_other_commands_pass(self):
        for line in ["git status", "grep -rn sims/ docs", 'git commit -m "python sims/02_rod.py"',
                     "python -I tools/docs_check.py", "ls sims/", "python -c 'import numpy'"]:
            self.assertIsNone(claude_hooks.normal_priority_run(line), line)

    # The reason says how to run it.
    def test_reason_says_how(self):
        self.assertIn("nice -n 10", claude_hooks.normal_priority_run("python sims/02_rod.py"))


# A scratch script on the project's Python goes in the visible window, or proves it is short with a timeout.
class ScratchRuns(unittest.TestCase):

    def test_unbounded_or_long_scratch_runs_are_blocked(self):
        for line in [".venv/Scripts/python -I C:/scratch/check.py", "nice -n 10 .venv/Scripts/python -I $S/check.py",
                     "timeout 11 .venv/Scripts/python -I $S/check.py", "timeout 1m .venv/Scripts/python $S/check.py",
                     '& "E:/Code/rotation/.venv/Scripts/python.exe" -I "C:/scratch/check.py"',
                     ".venv\\Scripts\\python.exe C:\\scratch\\check.py", ".venv/Scripts/python -c 'import numpy'",
                     "cd /x && .venv/Scripts/python - <<'EOF'\nprint(1)\nEOF\n",
                     ".venv/Scripts/python C:/scratch/sims/check.py"]:
            with self.subTest(line=line):
                self.assertIsNotNone(claude_hooks.unseen_scratch_run(line))

    def test_short_visible_and_repo_runs_pass(self):
        for line in ["timeout 10 nice -n 10 .venv/Scripts/python -I $S/check.py",
                     "nice -n 10 timeout 5s .venv/Scripts/python -I $S/check.py",
                     "python -I tools/visible_run.py --timeout 60 C:/scratch/check.py",
                     "nice -n 10 .venv/Scripts/python -I sims/01_dumbbell.py",
                     ".venv/Scripts/python -I ./tools/run_tests.py", ".venv/Scripts/python -m pip list",
                     f".venv/Scripts/python -I {claude_hooks.REPO_ROOT.as_posix()}/tools/run_tests.py",
                     ".venv/Scripts/python --version", "python -I C:/scratch/edit.py", "ls .venv/Scripts",
                     'git commit -m ".venv/Scripts/python x.py"']:
            with self.subTest(line=line):
                self.assertIsNone(claude_hooks.unseen_scratch_run(line))

    def test_reason_says_how(self):
        self.assertIn("tools/visible_run.py", claude_hooks.unseen_scratch_run(".venv/Scripts/python x.py"))


class MainBranch(unittest.TestCase):
    # Every commit straight onto main skips the branch flow, docs-only ones too (CLAUDE.md rule 8).
    def test_commit_on_main_is_blocked(self):
        for line in ['git commit -m "x"', "git add -A && git commit -q -F msg.txt", "git -C E:/Code/rotation commit",
                     'git -c user.name=x commit -m "y"']:
            self.assertIsNotNone(claude_hooks.main_branch_problem(line, "main", False), line)

    # The reasons name the rule: branches (rule 8).
    def test_reasons_name_the_rule(self):
        self.assertIn("rule 8", claude_hooks.main_branch_problem('git commit -m "x"', "main", False))
        self.assertIn("rule 8", claude_hooks.main_branch_problem("git merge lattice", "main", False))

    # Finishing a merge (after resolving conflicts) commits on main legitimately.
    def test_commit_finishing_a_merge_passes(self):
        self.assertIsNone(claude_hooks.main_branch_problem("git commit --no-edit", "main", True))

    # Feature branches commit freely; commands that only mention a commit pass.
    def test_other_commands_pass(self):
        self.assertIsNone(claude_hooks.main_branch_problem('git commit -m "x"', "claude-hooks", False))
        self.assertIsNone(claude_hooks.main_branch_problem('git log --grep "commit"', "main", False))
        self.assertIsNone(claude_hooks.main_branch_problem("git show HEAD:commit.txt", "main", False))

    # Merges into main keep the branch visible in history; stopping a merge is not a merge.
    def test_merges(self):
        self.assertIsNotNone(claude_hooks.main_branch_problem("git merge claude-hooks", "main", False))
        self.assertIsNotNone(claude_hooks.main_branch_problem("git merge --ff-only claude-hooks", "main", False))
        self.assertIsNone(claude_hooks.main_branch_problem("git merge --no-ff claude-hooks -F m.txt", "main", False))
        self.assertIsNone(claude_hooks.main_branch_problem("git merge --abort", "main", True))
        self.assertIsNone(claude_hooks.main_branch_problem("git merge main", "claude-hooks", False))

    # A branch made earlier in the same command, joined by && so the commit runs only if it was made, is the
    # commit's branch.
    def test_branch_made_in_the_same_command(self):
        for line in ["git checkout -b x && git add -A && git commit -m y", "git switch -c x && git commit",
                     "git switch --create x && git commit", "git checkout -B x && git commit"]:
            self.assertEqual(claude_hooks.commit_branch(line, "main"), "x", line)
            self.assertIsNone(claude_hooks.main_branch_problem(line, "main", False), line)

    # Joined by anything but &&, the commit runs on main even when making the branch failed.
    def test_branch_made_without_and_is_main(self):
        for line in ["git switch -c x; git commit", "git switch -c x\ngit commit", "git switch -c x || git commit",
                     "git switch -c x && git add -A; git commit", "git commit && git switch -c x"]:
            self.assertEqual(claude_hooks.commit_branch(line, "main"), "main", line)
            self.assertIsNotNone(claude_hooks.main_branch_problem(line, "main", False), line)

    # The refusal says how to make the branch so the commit sees it.
    def test_refusal_says_how(self):
        self.assertIn("&&", claude_hooks.main_branch_problem("git switch -c x; git commit", "main", False))

    # Switching to an existing branch, or naming a file, is not making one.
    def test_other_checkouts_change_nothing(self):
        self.assertEqual(claude_hooks.commit_branch("git checkout a.txt && git commit", "main"), "main")
        self.assertEqual(claude_hooks.commit_branch("git commit", "feature"), "feature")


class Heredocs(unittest.TestCase):
    # The Bash tool turns \n in a heredoc's body into a real line break, breaking escapes (docs/MISTAKES.md).
    def test_backslash_in_a_body_is_blocked(self):
        for line in ["python - <<'EOF'\nprint('a\\nb')\nEOF", 'cat > a.py <<EOF\nx = "\\t"\nEOF\nls']:
            self.assertIsNotNone(claude_hooks.heredoc_backslash(line), line)

    # The refusal names what to do instead.
    def test_refusal_says_how(self):
        self.assertIn("Write", claude_hooks.heredoc_backslash("python - <<'EOF'\n'\\n'\nEOF"))

    # Bodies without a backslash, and backslashes outside a body, pass.
    def test_others_pass(self):
        for line in ["cat > a.txt <<'EOF'\nplain\nEOF", "ls C:\\x", "git commit -F msg.txt"]:
            self.assertIsNone(claude_hooks.heredoc_backslash(line), line)


class Backups(unittest.TestCase):
    # A copy made into /tmp or above the repo outlives the session's scratchpad (docs/MISTAKES.md).
    def test_copy_into_tmp_or_above_the_repo_is_blocked(self):
        for line in ["cp rotation/a.py /tmp/a.bak", "cp a.py ../a.py.bak", "Copy-Item rotation/a.py /tmp/a.bak",
                     "cd x && cp -r rotation /tmp/", "cp a.py ..", "copy a.py C:/tmp/a.bak"]:
            self.assertIsNotNone(claude_hooks.backup_outside(line), line)

    # The refusal names where backups go.
    def test_refusal_says_where(self):
        self.assertIn("scratchpad", claude_hooks.backup_outside("cp a /tmp/a"))

    # Copying back from there, inside the repo, or into the scratchpad passes; so does /tmp named in a message.
    def test_others_pass(self):
        for line in ["cp /tmp/a.bak rotation/a.py", "cp a b", "cp a.py D:/temp/claude/s/1/scratchpad/a",
                     "git commit -m 'cp a /tmp/b'", "ls /tmp"]:
            self.assertIsNone(claude_hooks.backup_outside(line), line)


class RoadmapLine(unittest.TestCase):
    # Each step's commit ticks or rewrites its roadmap line (CLAUDE.md, Docs): code changed without it is blocked.
    def test_code_without_the_roadmap_is_blocked(self):
        for changed in [["tools/docs_check.py"], ["rotation/lattice.py", "docs/BUILDLOG.md"],
                        ["sims/01_dumbbell.py"], ["tests/test_lattice.py"]]:
            self.assertIsNotNone(claude_hooks.roadmap_problem(changed, "lattice", False), changed)

    def test_code_with_the_roadmap_passes(self):
        self.assertIsNone(claude_hooks.roadmap_problem(["tools/x.py", "ROADMAP.md"], "lattice", False))

    # Research and docs alone are not a step's code.
    def test_docs_alone_pass(self):
        self.assertIsNone(claude_hooks.roadmap_problem(["docs/research/LATTICE.md"], "lattice", False))

    # A merge commit brings others' commits, each of which passed; main has its own check (MainBranch).
    def test_merges_and_main_pass(self):
        self.assertIsNone(claude_hooks.roadmap_problem(["tools/x.py"], "lattice", True))
        self.assertIsNone(claude_hooks.roadmap_problem(["tools/x.py"], "main", False))

    # The hook runs before the line, so a tick by `sed -i` earlier in it counts, through a chain of && only, which
    # stops if the edit failed.
    def test_a_roadmap_edit_earlier_in_the_line_counts(self):
        for line in ["sed -i 's/- \\[ \\] x/- [x] x/' ROADMAP.md && git add -A && git commit -m 'x'",
                     "sed -i -e 's/a/b/' ROADMAP.md docs/BUILDLOG.md && git commit -m x"]:
            self.assertTrue(claude_hooks.roadmap_edited_before_commit(line), line)
            self.assertIsNone(claude_hooks.roadmap_problem(["tools/x.py"], "lattice", False, True), line)

    def test_a_roadmap_edit_counts_only_by_sed_i_joined_by_and(self):
        for line in ["sed -i 's/a/b/' ROADMAP.md; git commit -m x", "grep x ROADMAP.md && git commit -m x",
                     "sed 's/a/b/' ROADMAP.md && git commit -m x", "sed -i 's/ROADMAP.md/b/' a.txt && git commit -m x",
                     "git commit -m x && sed -i 's/a/b/' ROADMAP.md", "git commit -m 'ticks ROADMAP.md'"]:
            self.assertFalse(claude_hooks.roadmap_edited_before_commit(line), line)


class VanishedFacts(unittest.TestCase):
    # A doc's facts: backticked names, link targets, numbers with a decimal, two digits or a unit (with it); not bare
    # one-digit counts, and a number inside backticks only as the name it is part of.
    def test_facts(self):
        text = ("Budgets of 8 KB and 120 characters (`LONGEST_ROADMAP_STEP`, `--frames 400`), timers at 1 s, 3 bonds, "
                "0.05 of a period, [the plan](docs/research/LATTICE.md), https://example.com/a, 16 ms.")
        self.assertEqual(claude_hooks.doc_facts(text),
                         ["`LONGEST_ROADMAP_STEP`", "`--frames 400`", "docs/research/LATTICE.md",
                          "https://example.com/a", "8 KB", "120", "1 s", "0.05", "16 ms"])

    # A fact moved to another doc, or kept reworded around it, is kept; one gone from every doc is named, by the doc
    # it was in. A doc deleted whole loses what no other doc holds.
    def test_vanished(self):
        old = {"docs/architecture/a.md": "Step at `dt_factor` 0.05, 400 px wide, 48 B.",
               "docs/architecture/gone.md": "Only here: 17 ms."}
        new = {"docs/architecture/a.md": "Step at 0.05 (`dt_factor`).", "README.md": "It was 400 px."}
        self.assertEqual(claude_hooks.vanished_facts(old, new),
                         [("docs/architecture/a.md", "48 B"), ("docs/architecture/gone.md", "17 ms")])
        self.assertEqual(claude_hooks.vanished_facts(old, {**new, "docs/architecture/c.md": "48 B, 17 ms"}), [])

    # A current doc's fact is kept only by a current doc, while the roadmap's, build log's and research's facts may
    # move anywhere.
    def test_records_keep_only_records(self):
        old = {"docs/architecture/a.md": "Records are 48 B.", "docs/BUILDLOG.md": "Measured 17 ms.",
               "docs/research/X.md": "The bound is 36 km/s, 64 KB."}
        new = {"docs/architecture/a.md": "Records.", "docs/BUILDLOG.md": "Records went to 48 B.",
               "ROADMAP.md": "17 ms", "docs/architecture/b.md": "36, 64 KB"}
        self.assertEqual(claude_hooks.vanished_facts(old, new), [("docs/architecture/a.md", "48 B")])

    # The reminder names each vanished fact up to a limit, and none when nothing vanished.
    def test_reminder(self):
        self.assertIsNone(claude_hooks.vanished_reminder([]))
        self.assertIn("docs/a.md: 48 B", claude_hooks.vanished_reminder([("docs/a.md", "48 B")]))
        many = claude_hooks.vanished_reminder([("docs/a.md", f"{n} ms") for n in range(10, 50)])
        self.assertIn("(and 10 more)", many)
        self.assertNotIn("45 ms", many)


class DocsReminder(unittest.TestCase):
    COVERING = {"rotation/": "docs/architecture/core.md", "rotation/lattice.py": "docs/architecture/lattice.md",
                "tools/hooks/": "docs/architecture/hooks.md", ".claude/settings.json": "docs/architecture/hooks.md"}

    # Changed code whose architecture file did not change is named with that file; the longest prefix wins.
    def test_stale_doc_is_named(self):
        reminder = claude_hooks.docs_reminder(["rotation/lattice.py", "rotation/measure.py"], self.COVERING)
        self.assertIn("rotation/lattice.py changed; docs/architecture/lattice.md did not", reminder)
        self.assertIn("rotation/measure.py changed; docs/architecture/core.md did not", reminder)

    # Changed code whose doc changed too, docs themselves and files outside the code pass.
    def test_described_changes_pass(self):
        self.assertIsNone(claude_hooks.docs_reminder(
            [".claude/settings.json", "tools/hooks/claude_hooks.py", "docs/architecture/hooks.md", "ROADMAP.md",
             ".gitignore", "sims/CLAUDE.md"], self.COVERING))

    # Code no Covers: line claims is named, so it gets a home.
    def test_uncovered_code_is_named(self):
        reminder = claude_hooks.docs_reminder(["sims/01_dumbbell.py"], self.COVERING)
        self.assertIn("sims/01_dumbbell.py changed; no docs/architecture file's Covers: line claims it", reminder)


class EndToEnd(unittest.TestCase):
    # A routine command passes silently: exit 0, nothing on stdout.
    def test_routine_command_passes(self):
        result = run_hook("commands", {"tool_name": "Bash",
                                       "tool_input": {"command": "nice -n 10 python -I sims/01_dumbbell.py"}})
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_scratch_run_blocks(self):
        result = run_hook("commands", {"tool_name": "Bash",
                                       "tool_input": {"command": ".venv/Scripts/python -I C:/scratch/check.py"}})
        self.assertEqual(result.returncode, 2)
        self.assertIn("tools/visible_run.py", result.stderr)

    # A simulation at normal priority is blocked: exit 2, the reason on stderr.
    def test_normal_priority_blocks(self):
        result = run_hook("commands", {"tool_name": "PowerShell",
                                       "tool_input": {"command": "python -I sims/01_dumbbell.py"}})
        self.assertEqual(result.returncode, 2)
        self.assertIn("nice -n 10", result.stderr)

    # A heredoc with a backslash is blocked through the commands check.
    def test_heredoc_backslash_blocks(self):
        result = run_hook("commands", {"tool_name": "Bash", "tool_input": {"command": "python - <<'EOF'\n'\\n'\nEOF"}})
        self.assertEqual(result.returncode, 2)
        self.assertIn("heredoc", result.stderr)


if __name__ == "__main__":
    # The report on stdout: PowerShell 5.1 wraps a program's stderr in error records, which clutter the suite's log.
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=1))
