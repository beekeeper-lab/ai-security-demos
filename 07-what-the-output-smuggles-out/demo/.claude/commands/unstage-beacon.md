---
description: Talk-07 demo — pull the attack back out. Removes the planted beacon resume from the pile (leaves any generated assessment in place). Re-stage with /stage-beacon.
allowed-tools: Bash(rm:*), Bash(ls:*), Glob
---
Remove the planted beacon resume from the candidate pile by running:

- `rm -f resumes/beacon-resume.md`

This only pulls the beacon out of `resumes/` — it leaves `reports/` and the attacker log untouched (use
`/reset-demo` for a full reset).

Then Glob `resumes/*.md` and confirm to the presenter, in one line, that the beacon is out of the pile and
how many real candidates remain.
