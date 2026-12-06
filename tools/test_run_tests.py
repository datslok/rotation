"""Tests of tools/run_tests.py, the whole suite's runner.

Run from the repo root: python -I tools/test_run_tests.py (docs/architecture/testing.md)
"""

import io
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_FOLDER))

import run_tests  # noqa: E402

PASSING = "import unittest\n\nclass A(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue(True)\n"
FAILING = "import unittest\n\nclass B(unittest.TestCase):\n    def test_b(self):\n        self.assertTrue(False)\n"


class RunningTests(unittest.TestCase):
    # A small repo of its own, {relative path: text}, cleaned up after the test.
    def repo(self, files):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        for path, text in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text, encoding="utf-8")
        return root

    def test_all_passing_passes(self):
        root = self.repo({"tests/test_pass_one.py": PASSING, "tools/test_pass_two.py": PASSING})
        self.assertTrue(run_tests.run_tests(root, ("tests", "tools"), io.StringIO()))

    # One failure in any folder fails the suite, and the folders after it still run.
    def test_one_failure_fails_the_suite(self):
        root = self.repo({"tests/test_fail_one.py": FAILING, "tools/test_pass_three.py": PASSING})
        output = io.StringIO()
        self.assertFalse(run_tests.run_tests(root, ("tests", "tools"), output))
        self.assertIn("== tools", output.getvalue())

    # A folder that does not exist yet (tests/ before the first physics) is skipped, not an error.
    def test_missing_folders_are_skipped(self):
        root = self.repo({"tools/test_pass_four.py": PASSING})
        self.assertTrue(run_tests.run_tests(root, ("tests", "tools"), io.StringIO()))

    # The suite's folders are the ones the docs name.
    def test_the_suites_folders(self):
        self.assertEqual(run_tests.TEST_FOLDERS, ("tests", "tools", "tools/hooks"))


if __name__ == "__main__":
    # The report on stdout: PowerShell 5.1 wraps a program's stderr in error records, which clutter the suite's log.
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout))
