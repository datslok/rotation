---
paths:
  - "**/*.md"
  - "docs/**"
---

# Where new information goes

Pick the narrowest home. One home per fact; elsewhere, link to it.

| Kind | Home | Read by Claude |
|---|---|---|
| A physics decision or prediction: what, the formula, why, the date | `docs/THEORY.md`, with what's still open; stepping, damping and measuring in `docs/METHOD.md`; pushes, figures and animations in `docs/SHOWING.md` | When looked up |
| A step, planned or done: one short line, its branch, the doc with its plan | `ROADMAP.md` | When looked up |
| Research and sources | `docs/research/<TOPIC>.md`, listed in `docs/INDEX.md` | When looked up |
| How the code and its tools work now | `docs/architecture/<system>.md`, its `Covers:` line naming its files | When looked up |
| Why, what was tried and measured (at most 10 bullets a branch) | `docs/BUILDLOG.md` | When looked up |
| What a simulation shows and why, its figures | `docs/simulations/<NAME>.md` in full; `README.md` its part of the story, told plainly (`docs/SHOWING.md`); its numbers in `docs/MEASURED.md` | When looked up |
| A mistake in Claude's work, and how often | `docs/MISTAKES.md`, its count raised when it happens again | When looked up |
| A rule for almost every task | root `CLAUDE.md` | Every session, in full |
| A rule across folders | `.claude/rules/<name>.md` with `paths:` | Only when matching files are touched |
| A procedure | `.claude/skills/<name>/SKILL.md` | Only when the skill is invoked |
| A local path or private fact | `CLAUDE.local.md` (git-ignored) | Every session |
| A check a tool can make | a test or a hook, not a rule | Never needs reading: it fails loudly |

- **Written for a reader,** in the user's voice (MathBook's style guide, "Voice"; path in `CLAUDE.local.md`): the essence first, then layers; "why" reduced to something more basic; symbols read out in plain words at first use. Short paragraphs of one idea, headings, bullets with a bold lead-in, tables where data is tabular. In files Claude reads as rules, no paragraph past four sentences.
- **README sections and simulation pages start with why:** what the figure shows and why it matters, then how it was made. Each page says what one unit of time is (√(m/k)).
- **Decisions carry who and when:** "the user's choice, Dec 6 2026"; standing rules in bold ("**Rule (the user's): …**"). Facts from memory are marked *(from memory)* until research checks them.
- **Derived and measured stay apart:** a prediction is named as one, with its formula; a result says which run gave it.
- Dense: no history outside `BUILDLOG.md`, `ROADMAP.md` and the dates on decisions. When something changes, rewrite its section; do not append.
- **Budgets** (checked by `tools/docs_check.py`): root `CLAUDE.md` 8 KB; each rule and skill 4 KB; `README.md`, `docs/THEORY.md`, each research, architecture and simulation file 20 KB; a `ROADMAP.md` step 120 characters of prose. Long logs split into 30 KB parts listed by their index.
- **Compact, never lose meaning:** every fact, number, reason and source survives, moved to its home when over budget; if trimming would lose meaning, split the file instead (`compact-docs` skill). Tell the user what was dropped and why.
- Each feature branch: its `BUILDLOG.md` entry, its architecture section, its `ROADMAP.md` line ticked with the branch, and the simulation's page and `README.md` if a figure changed.
- No personal information anywhere in the repo (CLAUDE.md, hard rule 9).
