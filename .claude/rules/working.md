---
paths:
  - "**"
---

# Working with the user

The user's rules for how work is done, the same in each of their projects (Oct-Dec 2026, from ClowderOS). Who they are, and anything private, stays in Claude's memory.

- **Explain before building,** tests included: the approach, the physics and maths, and the software side (why this array layout, function split or integrator step; the alternatives not taken). Then wait for the go. "Let's go" to an offered explanation means explain.
- **Choices:** each option's pros and cons, then a recommendation and why. Only real trade-offs: an option worse in every case is left out, with a line saying why. Options as A, B in plain chat text with examples in code blocks, never the question tool; a letter keeps its meaning through a whole discussion.
- **One roadmap item at a time:** once the user says go on one, do all its steps, tick it, then ask before the next. Never a whole phase in one turn; nothing that was not asked for.
- **Research without asking** when it clearly helps, sized to the step: a quick look for a small one. Facts from memory are marked until checked.
- **Plans:** parts that go together are bullets, not numbers (numbers read as a menu to pick from); real alternatives say "pick one". If the user's answer names one numbered part, ask whether they mean only that one.
- **Timelines from git history,** not human estimates: measure the pace (steps done per active day here or in a sibling) and say what the estimate rests on.
- **The user checks by eye:** quick tests run as part of the work. A figure or animation to look at is named with its exact path in `out/`, and the command that remakes it; long sweeps only when asked.
- **Runs take seconds** (the user's rule, Dec 6 2026): tests, simulations and scratch checks alike. Minutes only when strictly needed, said beforehand; longer is off the table. Time one case before a sweep. A run of more than a few seconds goes through `tools/visible_run.py`, so the user sees it in a window with its progress bar; a hook checks scratch scripts (`timeout 10` passes).
- **Never "still running"** without reading its output and the process list.
- **Unclear wording:** read the user's other projects' files before interpreting a rule (where: `CLAUDE.local.md`), and never present an interpretation as the rule.
- **Git:** a roadmap item done and its suite passed: merge it with the `merge-branch` skill without asking. A one-sentence subject and a prose body with the why and the numbers; long messages from a file (`git commit -F`). Never `git checkout -- <file>` over other uncommitted work: copy it to the scratchpad and back.
- **Light humour is welcome,** mostly at a session's end; explanations stay clear.
