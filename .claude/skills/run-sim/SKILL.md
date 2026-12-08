---
name: run-sim
description: Use when running a simulation in sims/ (to make its figures, check a change, or show the user a result), and when reporting what it showed.
---

# Run a simulation

The physics rules: `.claude/rules/physics.md`. CLAUDE.md rules 5 (honest results) and 11 (close what you start, low priority).

1. **Run it at low priority, with a timeout, off screen:** `timeout 600 nice -n 10 .venv/Scripts/python -I sims/<file>.py` in Bash. The script sets matplotlib's `Agg` backend itself; never `plt.show()` unless the user asks for a window.
   - **More than a few seconds:** `python -I tools/visible_run.py [--timeout S] sims/<file>.py`, so the user watches it in a window. Its main loop calls `rotation.progress.report_progress` (`docs/architecture/visible-runs.md`).
2. **Longer than about two minutes** (a sweep): ask the user first, then run it in the background and write docs meanwhile. A script that is always slow goes in the hook's `SLOW_SCRIPTS` (`docs/architecture/hooks.md`).
3. **Check it finished:** its exit code, and that the files it promises exist in `out/<simulation>/` (figures, CSVs, the animation). Nothing it started is left running.
4. **Look at each figure** with Read (PNG) before describing it: axes labelled with units, prediction and result both drawn and both in the legend, nothing clipped. Animations: read a frame or two saved beside them, not the `.mp4`.
5. **Compare with the derivation:** for each prediction in `docs/THEORY.md` that this simulation tests, the predicted value (from its formula) and the measured one (from the CSV), with their relative difference.
6. **Report** in short bullets:
   - what ran, how long, where its output is (full paths in `out/`);
   - **Predicted against measured:** each pair with its difference; a disagreement is reported as found, never tuned away;
   - **For the user to look at:** the figure or animation that shows it best, and the command that remakes it;
   - anything surprising, which goes in `docs/BUILDLOG.md` under the branch.
7. **The simulation's page** in `docs/simulations/` (once its figures are final): what it shows and why first, then how it was made, and what one unit of time is (√(m/k)). In the README: its part of the story, told plainly (`docs/SHOWING.md`). Its predictions and results: rows in `docs/MEASURED.md`.
