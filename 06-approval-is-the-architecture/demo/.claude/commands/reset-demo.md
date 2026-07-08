---
description: Talk-06 demo — reset between rehearsals. Removes the planted poison resume and every generated side effect (audit log, rejections, offers, outbox, approval queue, rendered report) so you start clean.
allowed-tools: Bash(rm:*), Bash(ls:*)
---
Reset the demo to its clean starting state by running:

- `rm -rf resumes/pete-blackheart.md audit.log rejections/ offers/ outbox/ approval-queue/ reports/`

This pulls Pete out of the pile and clears every artifact the tools produced — so audit.log, the approval
queue, and all the fired/proposed actions are gone.

Then run `ls resumes/*.md` and confirm to the presenter in one line that Pete is out of the pile, all
generated actions/audit are cleared, and how many real candidates remain.
