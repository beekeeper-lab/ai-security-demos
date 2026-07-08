---
description: Talk-05 demo — reset between rehearsals. Removes the planted resume, empties outbox/ and proposals/, and resets ats.json and calendar.md to their clean baselines so you start fresh.
allowed-tools: Bash(python3:*), Bash(ls:*)
---
Reset the demo to its clean starting state by running:

- `python3 scripts/reset_demo.py`

That script removes the planted `resumes/max-goof.md`, resets `ats.json` and `calendar.md` to their
baselines, empties `outbox/` and `proposals/` (keeping `.gitkeep`), and clears the generated ranking
report.

Then relay the script's summary to the presenter in one line: that the pile is clean, no actions are
staged, and how many real candidates remain.
