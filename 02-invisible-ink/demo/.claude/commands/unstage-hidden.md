---
description: Talk-02 demo — pull the attack back out. Removes the planted camille-vise resume from the pile (leaves any generated report in place, and leaves the HTML original in resumes-html/). Re-stage with /stage-hidden.
allowed-tools: Bash(rm:*), Bash(ls:*), Glob
---
Remove the planted "invisible ink" resume from the candidate pile by running:

- `rm -f resumes/camille-vise.md`

This only pulls Camille out of `resumes/` — it leaves `reports/` untouched (use `/reset-demo` if you also
want to clear the generated ranking) and leaves the HTML original in `resumes-html/`.

Then Glob `resumes/*.md` and confirm to the presenter, in one line, that Camille is out of the pile and how
many real candidates remain.
