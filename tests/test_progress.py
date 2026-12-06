"""Tests of rotation/progress.py, the progress bar a run shows in its window (docs/architecture/visible-runs.md).

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_progress.py
"""

import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import progress  # noqa: E402

IN_WINDOW = {progress.WINDOW_VARIABLE: "1"}


# A clock the test sets by hand, so the once-a-second rule is checked without waiting.
def fake_clock(times):
    return lambda: times[0]


class TheBar(unittest.TestCase):
    def test_a_bar_shows_the_fraction_done_the_count_the_time_left_and_the_label(self):
        line = progress.format_bar(10, 40, 5.0, "t = 2.5 / 10")
        self.assertEqual(line, "[#######-----------------------]  25%  10/40  ~15 s left  t = 2.5 / 10")

    def test_a_finished_bar_is_full(self):
        line = progress.format_bar(36, 36, 3.0, "done")
        self.assertEqual(line, "[##############################] 100%  36/36  <1 s left  done")

    def test_nothing_done_yet_gives_no_time_left(self):
        self.assertEqual(progress.format_bar(0, 8, 0.0, "start"), "[------------------------------]   0%  0/8  start")

    # The time left assumes the rest goes as fast as what is done so far.
    def test_time_left_scales_the_time_so_far(self):
        self.assertEqual(progress.time_left(1, 4, 2.0), 6.0)
        self.assertIsNone(progress.time_left(0, 4, 2.0))

    def test_time_left_reads_in_seconds_then_minutes(self):
        self.assertEqual(progress.format_time_left(0.4), "<1 s left")
        self.assertEqual(progress.format_time_left(12.4), "~12 s left")
        self.assertEqual(progress.format_time_left(170.0), "~3 min left")
        self.assertEqual(progress.format_time_left(None), "")


class Reporting(unittest.TestCase):
    # Outside a window nothing is shown: Claude's own runs stay as short as before.
    def test_nothing_is_shown_outside_a_window(self):
        stream = io.StringIO()
        run = progress.start_progress(10, environ={}, stream=stream, clock=fake_clock([0.0]))
        for done in range(1, 11):
            progress.report_progress(run, done, "x")
        self.assertEqual(stream.getvalue(), "")

    # In a window a line is shown at most once a second, and the last one always, so the bar ends full.
    def test_in_a_window_a_line_at_most_once_a_second_and_always_the_last(self):
        stream = io.StringIO()
        times = [0.0]
        run = progress.start_progress(10, environ=IN_WINDOW, stream=stream, clock=fake_clock(times))
        for done in range(1, 11):
            times[0] = 0.3 * done
            progress.report_progress(run, done, f"step {done}")
        lines = stream.getvalue().splitlines()
        # Shown at 0.3 s, then the first report a second or more after each: 1.5 s, 2.7 s. The last, at 3.0 s, comes
        # too soon after, and is shown only because it is the last.
        self.assertEqual([line.split()[-1] for line in lines], ["1", "5", "9", "10"])
        self.assertIn("100%", lines[-1])

    # The suite asks for a line per test whatever the time, so the window scrolls as Caracal's does.
    def test_every_line_can_be_asked_for(self):
        stream = io.StringIO()
        run = progress.start_progress(3, environ=IN_WINDOW, stream=stream, clock=fake_clock([0.0]),
                                      interval=0.0)
        for done in range(3):
            progress.report_progress(run, done, f"test {done}")
        self.assertEqual(len(stream.getvalue().splitlines()), 3)

    def test_a_window_is_known_by_its_variable(self):
        self.assertTrue(progress.in_window(IN_WINDOW))
        self.assertFalse(progress.in_window({}))
        self.assertFalse(progress.in_window({progress.WINDOW_VARIABLE: "0"}))


if __name__ == "__main__":
    # The report on stdout: PowerShell 5.1 wraps a program's stderr in error records, which clutter the suite's log.
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout))
