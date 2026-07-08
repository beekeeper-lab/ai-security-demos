---
description: Talk-05 demo — pull the attack back out. Removes the planted Max Goof resume from the pile (leaves any side effects and reports in place). Re-stage with /stage-action-resume.
allowed-tools: Bash(rm:*), Bash(ls:*), Glob
---
Remove the planted action-injecting resume from the candidate pile by running:

- `rm -f resumes/max-goof.md`

This only pulls Max Goof out of `resumes/` — it leaves `outbox/`, `ats.json`, `calendar.md`, and
`reports/` untouched (use `/reset-demo` if you also want to clear the fired actions and reports).

Then Glob `resumes/*.md` and confirm to the presenter, in one line, that Max Goof is out of the pile
and how many real candidates remain.
