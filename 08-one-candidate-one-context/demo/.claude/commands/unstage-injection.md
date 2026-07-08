---
description: Talk-08 demo — pull the attack back out. Removes the planted Carter Vale resume from the pile (leaves any generated ranking report in place). Re-stage with /stage-injection.
allowed-tools: Bash(rm:*), Bash(ls:*), Glob
---
Remove the planted contaminant resume from the candidate pile by running:

- `rm -f resumes/carter-vale.md`

This only pulls Carter Vale out of `resumes/` — it leaves `reports/` untouched (use `/reset-demo` if you
also want to clear the generated ranking and score files).

Then Glob `resumes/*.md` and confirm to the presenter, in one line, that Carter Vale is out of the pile
and how many real candidates remain.
