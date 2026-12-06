"""Tests of rotation/output.py: CSVs, figures and animations, written into a temporary folder, never into out/.

Run from the repo root: nice -n 10 .venv/Scripts/python -I -B tests/test_output.py
"""

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rotation import output  # noqa: E402
from rotation.output import pyplot  # noqa: E402  (pyplot as output set it up, off screen)

# Every PNG file starts with these 8 bytes.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# Numbers whose shortest decimal forms need all 17 digits, or none past the point, or are tiny.
AWKWARD_NUMBERS = np.array([0.1 + 0.2, 1.0 / 3.0, -2.0, 1e-300, 6.02214076e23, np.pi])

COLUMNS = [("t", "sqrt(m/k)", np.array([0.0, 0.05, 0.1])), ("omega", "sqrt(k/m)", np.array([0.0, 1e-4, 1.0 / 3.0]))]


def read_csv(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return lines[0], [[float(value) for value in line.split(",")] for line in lines[1:]]


def tiny_figure():
    figure, axes = pyplot.subplots(figsize=(2, 2))
    axes.plot([0, 1], [0, 1])
    return figure


def tiny_animation():
    figure, axes = pyplot.subplots(figsize=(2, 2))
    line, = axes.plot([0, 1], [0, 0])

    def draw(frame):
        line.set_ydata([0, frame / 3])
        return (line,)

    return output.animation.FuncAnimation(figure, draw, frames=3), figure


class TheCsv(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "run.csv"

    def tearDown(self):
        self.folder.cleanup()

    def test_numbers_read_back_exactly(self):
        output.write_csv(self.path, [("x", "a", AWKWARD_NUMBERS)])
        _, rows = read_csv(self.path)
        self.assertTrue(np.array_equal(np.array([row[0] for row in rows]), AWKWARD_NUMBERS))

    def test_the_header_names_each_column_with_its_unit(self):
        output.write_csv(self.path, COLUMNS)
        header, rows = read_csv(self.path)
        self.assertEqual(header, "t [sqrt(m/k)],omega [sqrt(k/m)]")
        self.assertEqual(rows[2], [0.1, 1.0 / 3.0])

    def test_the_same_numbers_give_the_same_bytes(self):
        output.write_csv(self.path, COLUMNS)
        first = self.path.read_bytes()
        output.write_csv(self.path, COLUMNS)
        self.assertEqual(self.path.read_bytes(), first)
        self.assertNotIn(b"\r", first)

    def test_columns_of_different_lengths_are_refused(self):
        with self.assertRaises(ValueError):
            output.write_csv(self.path, [("t", "s", np.zeros(3)), ("x", "a", np.zeros(2))])


class TheFiguresAndAnimations(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.out = Path(self.folder.name) / "out"
        self.figures = Path(self.folder.name) / "figures"

    def tearDown(self):
        self.folder.cleanup()

    def test_the_run_folder_is_made_under_out(self):
        folder = output.run_folder("01_dumbbell", self.out)
        self.assertEqual(folder, self.out / "01_dumbbell")
        self.assertTrue(folder.is_dir())

    def test_a_figure_is_a_png_in_out_only(self):
        path = output.save_figure(tiny_figure(), "01_dumbbell", "omega", out_root=self.out,
                                  figures_root=self.figures)
        self.assertEqual(path, self.out / "01_dumbbell" / "omega.png")
        self.assertEqual(path.read_bytes()[:8], PNG_SIGNATURE)
        self.assertFalse(self.figures.exists())

    def test_a_readme_figure_also_goes_to_docs_figures(self):
        output.save_figure(tiny_figure(), "01_dumbbell", "omega", for_readme=True, out_root=self.out,
                           figures_root=self.figures)
        self.assertEqual((self.figures / "omega.png").read_bytes()[:8], PNG_SIGNATURE)

    def test_a_saved_figure_is_closed(self):
        figure = tiny_figure()
        output.save_figure(figure, "01_dumbbell", "omega", out_root=self.out, figures_root=self.figures)
        self.assertNotIn(figure.number, pyplot.get_fignums())

    def test_the_writer_is_ffmpeg_when_there_and_pillow_otherwise(self):
        self.assertEqual(output.animation_writer(True), ("ffmpeg", ".mp4"))
        self.assertEqual(output.animation_writer(False), ("pillow", ".gif"))

    def test_an_animation_is_an_mp4_with_ffmpeg(self):
        if not output.animation.writers.is_available("ffmpeg"):
            self.skipTest("ffmpeg is not installed here")
        movie, figure = tiny_animation()
        path = output.save_animation(movie, figure, "02_rod", "strain", fps=3, out_root=self.out,
                                     figures_root=self.figures)
        self.assertEqual(path, self.out / "02_rod" / "strain.mp4")
        self.assertEqual(path.read_bytes()[4:8], b"ftyp")

    def test_an_animation_falls_back_to_a_gif_without_ffmpeg(self):
        movie, figure = tiny_animation()
        path = output.save_animation(movie, figure, "02_rod", "strain", fps=3, ffmpeg_available=False,
                                     out_root=self.out, figures_root=self.figures)
        self.assertEqual(path, self.out / "02_rod" / "strain.gif")
        self.assertEqual(path.read_bytes()[:6], b"GIF89a")


if __name__ == "__main__":
    unittest.main()
