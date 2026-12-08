"""Tests of tools/docs_check.py, the checks that keep the docs true and small.

Run from the repo root: python -I tools/test_docs_check.py (docs/architecture/docs-check.md)
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_FOLDER))

import docs_check  # noqa: E402

TWELVE = "one two three four five six seven eight nine ten eleven twelve"


# Each test builds a small repo of its own in a temporary folder: {relative path: text}.
class FakeRepo:
    def __init__(self, files):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        for path, text in files.items():
            self.write(path, text)

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8", newline="\n")

    def close(self):
        self.folder.cleanup()


class RepoTest(unittest.TestCase):
    def repo(self, files):
        repo = FakeRepo(files)
        self.addCleanup(repo.close)
        return repo.root

    def assertOneProblem(self, problems, *parts):
        self.assertEqual(len(problems), 1, problems)
        for part in parts:
            self.assertIn(part, problems[0])


BUDGETS = {
    "CLAUDE.md": 8,
    ".claude/rules/docs.md": 4,
    ".claude/skills/run-sim/SKILL.md": 4,
    "sims/CLAUDE.md": 4,
    "README.md": 20,
    "docs/architecture/lattice.md": 20,
    "docs/research/LATTICE.md": 20,
    "docs/simulations/ROD.md": 20,
    "docs/THEORY.md": 20,
    "docs/BUILDLOG.md": 30,
    "docs/buildlog/phase-1.md": 30,
}


class Budgets(RepoTest):
    def test_files_at_their_budget_pass(self):
        root = self.repo({path: "x" * kilobytes * 1024 for path, kilobytes in BUDGETS.items()})
        self.assertEqual(docs_check.check_budgets(root), [])

    def test_each_kind_of_file_one_byte_over_is_named(self):
        for path, kilobytes in BUDGETS.items():
            with self.subTest(path=path):
                root = self.repo({path: "x" * (kilobytes * 1024 + 1)})
                self.assertOneProblem(docs_check.check_budgets(root), path, f"{kilobytes} KB")


class RuleLines(RepoTest):
    def test_a_wall_of_prose_in_a_rule_file_is_named_with_its_line(self):
        root = self.repo({".claude/rules/docs.md": "# Docs\n\n" + "word " * 81 + "\n"})
        self.assertOneProblem(docs_check.check_rule_lines(root), ".claude/rules/docs.md:3")

    def test_table_rows_and_code_blocks_may_be_long(self):
        long = "x" * 500
        root = self.repo({"CLAUDE.md": f"| {long} |\n```\n{long}\n```\n" + "short line\n"})
        self.assertEqual(docs_check.check_rule_lines(root), [])

    def test_only_files_claude_reads_as_rules_are_checked(self):
        root = self.repo({"docs/architecture/lattice.md": "word " * 100 + "\n"})
        self.assertEqual(docs_check.check_rule_lines(root), [])


class RoadmapSteps(RepoTest):
    def test_a_long_step_is_named_with_its_line(self):
        root = self.repo({"ROADMAP.md": "# Roadmap\n\n- [ ] " + "x" * 121 + "\n- [x] short\n"})
        self.assertOneProblem(docs_check.check_roadmap_steps(root), "ROADMAP.md:3", "121")

    def test_a_step_of_120_characters_passes(self):
        root = self.repo({"ROADMAP.md": "- [ ] " + "x" * 120 + "\n"})
        self.assertEqual(docs_check.check_roadmap_steps(root), [])

    def test_code_and_link_targets_do_not_count(self):
        step = "x" * 100 + " `" + "a" * 50 + "` [plan](" + "docs/" * 20 + ")"
        root = self.repo({"ROADMAP.md": "- [ ] " + step + "\n"})
        self.assertEqual(docs_check.check_roadmap_steps(root), [])

    def test_substeps_are_steps_too(self):
        root = self.repo({"ROADMAP.md": "- [ ] Step\n  - [ ] 1. " + "x" * 120 + "\n"})
        self.assertOneProblem(docs_check.check_roadmap_steps(root), "ROADMAP.md:2")

    def test_other_lines_are_not_steps(self):
        root = self.repo({"ROADMAP.md": "Milestone: " + "x" * 200 + "\n- plain bullet " + "x" * 200 + "\n"})
        self.assertEqual(docs_check.check_roadmap_steps(root), [])


class Paths(RepoTest):
    def test_paths_that_exist_pass(self):
        root = self.repo({
            "CLAUDE.md": "See `tools/check.py`, `rotation/`, `rotation/lattice.py`, `rotation/lattice` and "
                         "`lattice.py`.\n",
            "tools/check.py": "",
            "rotation/lattice.py": "",
        })
        self.assertEqual(docs_check.check_paths(root), [])

    def test_a_path_from_the_docs_own_folder_passes(self):
        root = self.repo({"docs/architecture/a.md": "See `b.md`, `../INDEX.md`.\n",
                          "docs/architecture/b.md": "", "docs/INDEX.md": ""})
        self.assertEqual(docs_check.check_paths(root), [])

    def test_a_missing_path_is_named_with_its_doc(self):
        root = self.repo({"docs/architecture/a.md": "Covers: `rotation/gone/`\n\nRead `tools/gone.py`.\n"})
        problems = docs_check.check_paths(root)
        self.assertEqual(len(problems), 2, problems)
        self.assertIn("docs/architecture/a.md:3: `tools/gone.py`", problems[1])

    def test_a_simulation_page_is_a_current_doc(self):
        root = self.repo({"docs/simulations/ROD.md": "Made by `sims/gone.py`.\n"})
        self.assertOneProblem(docs_check.check_paths(root), "docs/simulations/ROD.md:1", "`sims/gone.py`")

    def test_a_missing_bare_file_name_is_named(self):
        root = self.repo({"README.md": "Run `gone.ps1`.\n"})
        self.assertOneProblem(docs_check.check_paths(root), "README.md:1", "`gone.ps1`")

    # Placeholders, wildcards, commands, flags, Windows paths, links, generated output and other names are not paths.
    def test_things_that_are_not_repo_paths_are_skipped(self):
        spans = ["docs/<name>.md", "*.md", "-B", "python -I tools/x.py", r"E:\Code", "https://a.org/b",
                 "out/02_rod/omega.csv", "out/", ".venv/Scripts/python", "omega.csv", ".gitattributes", "np.cross",
                 "~/.rotation-private.txt", "//", "/", "a/b=1"]
        root = self.repo({"CLAUDE.md": " ".join(f"`{span}`" for span in spans) + "\n"})
        self.assertEqual(docs_check.check_paths(root), [])

    def test_plans_history_theory_and_research_may_name_what_does_not_exist_yet(self):
        root = self.repo({
            "ROADMAP.md": "- [ ] `sims/03_stiffness_sweep.py`\n",
            "docs/BUILDLOG.md": "`rotation/old.py` was dropped.\n",
            "docs/THEORY.md": "`sims/05_slow_and_fast.py` will check it.\n",
            "docs/research/LATTICE.md": "`rotation/relativistic/` later.\n",
        })
        self.assertEqual(docs_check.check_paths(root), [])

    def test_code_blocks_are_skipped(self):
        root = self.repo({"CLAUDE.md": "```\n`rotation/example.py`\n```\n"})
        self.assertEqual(docs_check.check_paths(root), [])

    # The checked folders may be named before they exist, but not files in them.
    def test_the_checks_own_folders_may_be_named_before_they_exist(self):
        root = self.repo({"CLAUDE.md": "`rotation/`, `sims/`, `tests/`, `tools/`, `docs/buildlog/`, `docs/research/` "
                                       "and `sims/gone.py`\n"})
        self.assertOneProblem(docs_check.check_paths(root), "CLAUDE.md:1", "`sims/gone.py`")


class Index(RepoTest):
    def test_every_doc_listed_passes(self):
        root = self.repo({
            "docs/INDEX.md": "| [architecture/lattice.md](architecture/lattice.md) | Lattice |\n"
                             "| [BUILDLOG.md](BUILDLOG.md) | Log |\n",
            "docs/architecture/lattice.md": "",
            "docs/BUILDLOG.md": "",
        })
        self.assertEqual(docs_check.check_index(root), [])

    def test_a_doc_missing_from_the_index_is_named(self):
        root = self.repo({"docs/INDEX.md": "# Docs index\n", "docs/architecture/lattice.md": ""})
        self.assertOneProblem(docs_check.check_index(root), "docs/architecture/lattice.md", "docs/INDEX.md")

    # Only a link lists a doc: its name in prose or code, or a link to another doc of the same name, does not.
    def test_a_doc_named_but_not_linked_is_missing(self):
        root = self.repo({
            "docs/INDEX.md": "`architecture/lattice.md`, architecture/lattice.md, [b](research/lattice.md)\n",
            "docs/architecture/lattice.md": "",
            "docs/research/lattice.md": "",
        })
        self.assertOneProblem(docs_check.check_index(root), "docs/architecture/lattice.md")


class Coverage(RepoTest):
    def test_code_under_a_covers_prefix_passes(self):
        root = self.repo({
            "docs/architecture/core.md": "# Core\n\nCovers: `rotation/`, `sims/`, `tests/`, `tools/check.py`\n",
            "rotation/lattice.py": "",
            "sims/01_dumbbell.py": "",
            "tests/test_lattice.py": "",
            "tools/check.py": "",
        })
        self.assertEqual(docs_check.check_coverage(root), [])

    def test_code_no_covers_line_claims_is_named(self):
        root = self.repo({
            "docs/architecture/lattice.md": "Covers: `rotation/lattice.py`\n",
            "rotation/lattice.py": "",
            "sims/01_dumbbell.py": "",
            "tools/check.py": "",
        })
        problems = docs_check.check_coverage(root)
        self.assertEqual(len(problems), 2, problems)
        self.assertIn("sims/01_dumbbell.py", problems[0])
        self.assertIn("tools/check.py", problems[1])

    # Python's caches and other files that are not code are no one's to describe.
    def test_files_that_are_not_code_are_skipped(self):
        root = self.repo({"rotation/__pycache__/lattice.cpython-313.pyc": "", "sims/notes.txt": ""})
        self.assertEqual(docs_check.check_coverage(root), [])

    # Each prefix with the doc claiming it, which the hooks' docs reminder names.
    def test_covering_docs(self):
        root = self.repo({
            "docs/architecture/lattice.md": "Covers: `rotation/lattice.py`\n",
            "docs/architecture/hooks.md": "# Hooks\n\nCovers: `tools/hooks/`, `.claude/settings.json`\n",
        })
        self.assertEqual(docs_check.covering_docs(root), {"rotation/lattice.py": "docs/architecture/lattice.md",
                                                          "tools/hooks/": "docs/architecture/hooks.md",
                                                          ".claude/settings.json": "docs/architecture/hooks.md"})

    def test_only_the_covers_line_claims(self):
        root = self.repo({"docs/architecture/lattice.md": "Covers: `rotation/lattice.py`\n\nSee `sims/`.\n",
                          "sims/01_dumbbell.py": ""})
        self.assertOneProblem(docs_check.check_coverage(root), "sims/01_dumbbell.py")


class Repeats(RepoTest):
    def test_twelve_words_in_two_docs_are_named_with_both_docs(self):
        root = self.repo({"README.md": f"Intro. {TWELVE}.\n", "docs/architecture/a.md": f"{TWELVE} and more\n"})
        self.assertOneProblem(docs_check.check_repeats(root), "README.md", "docs/architecture/a.md", TWELVE)

    def test_eleven_shared_words_pass(self):
        eleven = TWELVE.rsplit(" ", 1)[0]
        root = self.repo({"README.md": f"{eleven} x\n", "docs/architecture/a.md": f"{eleven} y\n"})
        self.assertEqual(docs_check.check_repeats(root), [])

    def test_a_link_both_docs_share_is_no_repeat(self):
        link = f"[video](https://example.org/{TWELVE.replace(' ', '/')}.mp4)"
        root = self.repo({"README.md": f"{link}\n", "docs/architecture/a.md": f"{link}\n"})
        self.assertEqual(docs_check.check_repeats(root), [])

    def test_a_link_in_the_middle_does_not_hide_a_repeat(self):
        linked = TWELVE.replace("seven", "[seven](a/b.md)")
        self.assertNotEqual(linked, TWELVE)
        root = self.repo({"README.md": f"{TWELVE}\n", "docs/architecture/a.md": f"{linked}\n"})
        self.assertEqual(len(docs_check.check_repeats(root)), 1)

    def test_case_punctuation_and_line_breaks_do_not_hide_a_repeat(self):
        shouted = TWELVE.upper().replace(" ", ", ", 3).replace("SEVEN ", "SEVEN\n")
        root = self.repo({"README.md": f"{TWELVE}\n", "docs/architecture/a.md": f"{shouted}\n"})
        self.assertEqual(len(docs_check.check_repeats(root)), 1)

    def test_a_pair_of_docs_is_named_once(self):
        thirteen = f"{TWELVE} thirteen fourteen"
        root = self.repo({"README.md": f"{thirteen}\n", "docs/architecture/a.md": f"{thirteen}\n"})
        self.assertEqual(len(docs_check.check_repeats(root)), 1)

    def test_each_pair_sharing_a_run_is_named(self):
        root = self.repo({"README.md": TWELVE, "docs/architecture/a.md": TWELVE, "docs/architecture/b.md": TWELVE})
        self.assertEqual(len(docs_check.check_repeats(root)), 2)

    def test_a_repeat_within_one_doc_passes(self):
        root = self.repo({"README.md": f"{TWELVE}\n\n{TWELVE}\n"})
        self.assertEqual(docs_check.check_repeats(root), [])

    def test_plans_history_theory_research_and_code_blocks_may_repeat(self):
        root = self.repo({
            "docs/architecture/a.md": f"{TWELVE}\n```\nsome code {TWELVE}\n```\n",
            "ROADMAP.md": TWELVE,
            "docs/BUILDLOG.md": TWELVE,
            "docs/THEORY.md": TWELVE,
            "docs/research/PLAN.md": TWELVE,
            "README.md": f"```\n{TWELVE}\n```\n",
        })
        self.assertEqual(docs_check.check_repeats(root), [])


class Report(RepoTest):
    def test_dates_in_current_docs_are_warned_of(self):
        root = self.repo({"README.md": "Built 2026-11-25.\nFixed on Nov 25.\n"})
        warnings = docs_check.docs_warnings(root)
        self.assertEqual(len(warnings), 2, warnings)
        self.assertIn("README.md:1", warnings[0])
        self.assertIn("README.md:2", warnings[1])

    # Decisions carry who made them and when (.claude/rules/docs.md): not history.
    def test_dates_on_the_users_decisions_are_not_warned_of(self):
        root = self.repo({"CLAUDE.md": "8. **Rule** (the user's rule, Dec 1 2026): x.\nThe user's choice, Dec 1 2026.\n"
                                       "(the user's choice, Nov 25, 2026)\nBuilt on Dec 1 2026.\n"})
        warnings = docs_check.docs_warnings(root)
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("CLAUDE.md:4", warnings[0])

    def test_measurements_are_warned_of(self):
        root = self.repo({"README.md": "A step takes 16 ms.\n"})
        self.assertEqual(len(docs_check.docs_warnings(root)), 1)

    def test_dates_in_code_in_code_blocks_or_in_history_are_not(self):
        root = self.repo({
            "README.md": "Run `--since 2026-11-25`.\n```\nNov 25\n```\n",
            "docs/BUILDLOG.md": "## Nov 25\n",
        })
        self.assertEqual(docs_check.docs_warnings(root), [])

    def test_names_the_code_has_pass(self):
        root = self.repo({
            "rotation/measure.py": "def angular_momentum(r, v, m):\n    pass\n\nREPEATED_RUN_WORDS = 12\n",
            "README.md": "`angular_momentum`, `angular_momentum()`, `RUN_WORDS`, `measure`, `omega`, `quit`\n",
        })
        self.assertEqual(docs_check.docs_warnings(root), [])

    # A span with spaces is code or a command, not one name.
    def test_spans_with_spaces_are_not_names(self):
        root = self.repo({"README.md": "`omega = J * d / I` and `best_fit(r, v) -> V`\n"})
        self.assertEqual(docs_check.docs_warnings(root), [])

    def test_hex_numbers_are_not_names(self):
        root = self.repo({"README.md": "After `E0` the next byte is `A0`-`BF`; after `ED` it is `80`-`9F`.\n"})
        self.assertEqual(docs_check.docs_warnings(root), [])

    # The docs check's own tests hold made-up names as data; they are not code.
    def test_names_only_in_the_docs_checks_tests_are_missing(self):
        root = self.repo({"tools/test_docs_check.py": "old_energy_split = 1\n", "README.md": "`old_energy_split`\n"})
        self.assertEqual(len(docs_check.docs_warnings(root)), 1)

    def test_a_name_of_several_missing_parts_is_warned_of_once(self):
        root = self.repo({"README.md": "`Lattice::build_bonds`\n"})
        self.assertEqual(len(docs_check.docs_warnings(root)), 1)

    def test_a_name_the_code_no_longer_has_is_warned_of_once(self):
        root = self.repo({
            "rotation/measure.py": "def angular_momentum():\n    pass\n",
            "README.md": "`old_energy_split` and `old_energy_split` and `angular_momentum_gone()`\n",
        })
        warnings = docs_check.docs_warnings(root)
        self.assertEqual(len(warnings), 2, warnings)
        self.assertIn("`old_energy_split`", warnings[0])
        self.assertIn("`angular_momentum_gone()`", warnings[1])

    def test_the_report_prints_warnings_and_never_fails(self):
        root = self.repo({"README.md": "Built 2026-11-25.\n", "CLAUDE.md": "x\n" * 5000})
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = docs_check.main(["--report"], root)
        self.assertEqual(code, 0)
        self.assertIn("README.md:1", output.getvalue())
        self.assertIn("1 docs warnings", output.getvalue())

    def test_the_check_fails_on_problems_and_ignores_warnings(self):
        root = self.repo({"README.md": "Built 2026-11-25.\n", "CLAUDE.md": "x\n" * 5000})
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = docs_check.main([], root)
        self.assertEqual(code, 1)
        self.assertIn("CLAUDE.md", output.getvalue())
        self.assertNotIn("2026-11-25", output.getvalue())


class WholeRun(RepoTest):
    def test_a_clean_repo_has_no_problems(self):
        root = self.repo({"CLAUDE.md": "# Rules\n\nShort.\n", "ROADMAP.md": "- [ ] A step\n"})
        self.assertEqual(docs_check.all_problems(root), [])

    def test_problems_from_every_check_are_gathered(self):
        root = self.repo({"CLAUDE.md": "short line\n" * 900, "ROADMAP.md": "- [ ] " + "x" * 200 + "\n"})
        self.assertEqual(len(docs_check.all_problems(root)), 2)


if __name__ == "__main__":
    # The report on stdout: PowerShell 5.1 wraps a program's stderr in error records, which clutter the suite's log.
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout))
