# Mistakes

Everything that goes wrong in Claude's work on this project: a shell that crashes, a command eaten or blocked, a bug made, a tool misread. **Rule (the user's, Dec 3 2026, from Caracal):** each goes here when it happens; one already here gets its count raised and its date updated. At 3, Claude proposes a rule, a skill or a hook that prevents it, and the line says which one was made.

Two hooks came with the setup because the same mistakes reached 3 in Caracal (its `docs/MISTAKES.md`): a heredoc holding a backslash, and a backup copied to /tmp or above the repo. Here they start at 0.

| Mistake | Count | Last | What prevents it |
|---|---|---|---|
| Lines cut from a test file by a range of numbers without reading the range: a constant the remaining tests used went with them | 1 | Dec 6 2026 | Read a range before deleting it; prefer Edit, or a rewrite of the whole file |
