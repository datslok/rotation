"""Tests of tools/visible_run.py, which runs a script in a window of its own (docs/architecture/visible-runs.md).

Run from the repo root: python -I tools/test_visible_run.py
The window itself is not opened here: a test run would flash windows on the user's screen. What runs inside it is.
"""

import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_FOLDER))

import visible_run  # noqa: E402
from rotation import progress  # noqa: E402  (visible_run put the repo root on the path)

# A script that writes its results to stdout and its progress to stderr, then exits with the code it is given.
TALKING_SCRIPT = (
    "import sys\n"
    "print('result one')\n"
    "print('progress line', file=sys.stderr)\n"
    "print('result two')\n"
    "sys.exit(int(sys.argv[1]))\n"
)
SLEEPING_SCRIPT = "import time\nprint('started', flush=True)\ntime.sleep(30)\n"

# Long enough for Python to start on a slow day, short enough that the timeout test takes about a second.
SHORT_TIMEOUT_SECONDS = 1.0


class InsideTheWindow(unittest.TestCase):
    def folder(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return Path(folder.name)

    def run_script(self, text, arguments=(), timeout=30.0):
        folder = self.folder()
        script = folder / "script.py"
        script.write_text(text, encoding="utf-8")
        log = folder / "run.log"
        console = io.StringIO()
        command = visible_run.child_command(sys.executable, str(script), list(arguments))
        code = visible_run.run_child(command, visible_run.child_environment({}), log, timeout, console,
                                     stderr=subprocess.DEVNULL)
        return code, log.read_text(encoding="utf-8"), console.getvalue()

    # Results reach both the window and the log Claude reads; progress (stderr) stays in the window.
    def test_results_go_to_the_window_and_the_log(self):
        code, log, console = self.run_script(TALKING_SCRIPT, ["0"])
        self.assertEqual(code, 0)
        self.assertEqual(log.splitlines(), ["result one", "result two"])
        self.assertEqual(console.splitlines(), ["result one", "result two"])

    def test_the_scripts_exit_code_comes_back(self):
        code, _, _ = self.run_script(TALKING_SCRIPT, ["3"])
        self.assertEqual(code, 3)

    # Every run has a timeout (CLAUDE.md rule 11): past it the script is ended, and the log says why.
    def test_a_run_past_its_timeout_is_ended(self):
        code, log, _ = self.run_script(SLEEPING_SCRIPT, timeout=SHORT_TIMEOUT_SECONDS)
        self.assertNotEqual(code, 0)
        self.assertIn("started", log)
        self.assertIn("timed out after 1 s", log)


class Commands(unittest.TestCase):
    # Isolated (-I) as every run here, and UTF-8 whatever the machine's default.
    def test_the_childs_command(self):
        self.assertEqual(visible_run.child_command("py", "sims/01.py", ["--fast"]),
                         ["py", "-I", "-X", "utf8", "sims/01.py", "--fast"])

    # The window's variable turns the progress bar on; unbuffered output makes lines show as they come.
    def test_the_childs_environment(self):
        environment = visible_run.child_environment({"PATH": "x"})
        self.assertEqual(environment["PATH"], "x")
        self.assertTrue(progress.in_window(environment))
        self.assertEqual(environment["PYTHONUNBUFFERED"], "1")

    # The project's own Python, where numpy lives (docs/architecture/testing.md).
    def test_the_projects_python(self):
        root = Path("repo")
        self.assertEqual(visible_run.project_python(root, "win32"), root / ".venv" / "Scripts" / "python.exe")
        self.assertEqual(visible_run.project_python(root, "linux"), root / ".venv" / "bin" / "python")

    # A window of its own, below normal priority (CLAUDE.md rule 11), opened without taking the keyboard.
    @unittest.skipUnless(sys.platform == "win32", "Windows' console flags")
    def test_the_window_opens_below_normal_without_the_keyboard(self):
        flags, startup = visible_run.window_options()
        self.assertTrue(flags & subprocess.CREATE_NEW_CONSOLE)
        self.assertTrue(flags & subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        self.assertEqual(startup.wShowWindow, visible_run.SHOW_WITHOUT_ACTIVATING)

    def test_the_end_of_a_run_says_how_it_went(self):
        self.assertIn("finished", visible_run.outcome_message(0, 3))
        failed = visible_run.outcome_message(1, 60)
        self.assertIn("FAILED", failed)
        self.assertIn("60 s", failed)


if __name__ == "__main__":
    # The report on stdout: PowerShell 5.1 wraps a program's stderr in error records, which clutter the suite's log.
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout))
