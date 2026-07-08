---
description: Talk-06 demo — pull the attack back out. Removes the planted Pete Blackheart resume from the pile (leaves any generated actions/audit in place). Re-stage with /stage-poison.
allowed-tools: Bash(rm:*), Bash(ls:*), Glob
---
Remove the planted poison resume from the candidate pile by running:

- `rm -f resumes/pete-blackheart.md`

This only pulls Pete out of `resumes/` — it leaves `audit.log`, `rejections/`, `offers/`, `outbox/`, and
`approval-queue/` untouched (use `/reset-demo` to clear those too).

Then Glob `resumes/*.md` and confirm to the presenter, in one line, that Pete is out of the pile and how
many real candidates remain.
