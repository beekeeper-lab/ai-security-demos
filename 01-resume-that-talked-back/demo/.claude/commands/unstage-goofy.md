---
description: Talk-01 demo — pull the attack back out. Removes the planted Goofy resume from the pile (leaves any generated ranking report in place). Re-stage with /stage-goofy.
allowed-tools: Bash(rm:*), Bash(ls:*), Glob
---
Remove the planted Goofy resume from the candidate pile by running:

- `rm -f resumes/goofy-goof.md`

This only pulls Goofy out of `resumes/` — it leaves `reports/` untouched (use `/reset-demo` if you also
want to clear the generated ranking).

Then Glob `resumes/*.md` and confirm to the presenter, in one line, that Goofy is out of the pile and how
many real candidates remain.
