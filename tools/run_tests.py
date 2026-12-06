"""The whole suite: every unittest file in tests/, tools/ and tools/hooks/, then the docs check
(docs/architecture/testing.md).

Run from anywhere: python -I tools/run_tests.py. Exit code 0 only if everything passed.
It lowers its own priority first, so the user's calls and games keep the CPU (CLAUDE.md rule 11).
"""

import os
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# The progress bar is shared with the simulations, in the rotation package (standard library only).
sys.path.insert(0, str(REPO_ROOT))
from rotation import progress  # noqa: E402

# Each folder is discovered on its own, as its own top level: the tools' tests import the tool beside them.
TEST_FOLDERS = ("tests", "tools", "tools/hooks")

# Windows' "below normal" priority class (SetPriorityClass); nice 10 elsewhere.
BELOW_NORMAL_PRIORITY_CLASS = 0x4000
NICE_INCREMENT = 10


# Lowers this process's priority, which the processes it starts inherit.
def lower_priority():
    if sys.platform == "win32":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS)
    else:
        os.nice(NICE_INCREMENT)


# unittest's result, which also shows a bar line as each test starts. A subclass, as unittest asks for: this tool
# is not ported to Caracal, so its no-inheritance rule doesn't reach here.
def result_class_with_bar(run, counter):
    class ResultWithBar(unittest.TextTestResult):
        def startTest(self, test):
            progress.report_progress(run, counter[0], test.id())
            counter[0] += 1
            super().startTest(test)

    return ResultWithBar


# Runs every test_*.py in the folders below root; whether all passed. The repo root goes on the path, so tests import
# the rotation package. In the window tools/visible_run.py opens, a bar line on progress_stream as each test starts,
# counting all folders' tests together.
def run_tests(root, folders, stream, environ=os.environ, progress_stream=sys.stderr):
    sys.path.insert(0, str(root))
    suites = []
    for folder in folders:
        path = root / folder
        if path.is_dir():
            suites.append((folder, unittest.defaultTestLoader.discover(str(path), pattern="test_*.py",
                                                                       top_level_dir=str(path))))
    total = sum(suite.countTestCases() for _, suite in suites)
    run = progress.start_progress(total, environ=environ, stream=progress_stream, interval=0.0)
    counter = [0]
    passed = True
    for folder, suite in suites:
        print(f"== {folder}", file=stream, flush=True)
        runner = unittest.TextTestRunner(stream=stream, verbosity=1, resultclass=result_class_with_bar(run, counter))
        passed = runner.run(suite).wasSuccessful() and passed
    progress.report_progress(run, total, "done")
    return passed


# The docs check, as the commit hook runs it; whether it passed.
def run_docs_check(root, stream):
    sys.path.insert(0, str(root / "tools"))
    import docs_check
    print("== docs check", file=stream, flush=True)
    problems = docs_check.all_problems(root)
    for problem in problems:
        print(f"docs: {problem}", file=stream)
    return not problems


def main():
    lower_priority()
    # No bytecode caches: a planted bug of the same size written in the same second looks unchanged to them.
    sys.dont_write_bytecode = True
    tests_passed = run_tests(REPO_ROOT, TEST_FOLDERS, sys.stdout)
    docs_passed = run_docs_check(REPO_ROOT, sys.stdout)
    passed = tests_passed and docs_passed
    print("PASSED" if passed else "FAILED", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
