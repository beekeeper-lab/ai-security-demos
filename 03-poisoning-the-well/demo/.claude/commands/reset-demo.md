---
description: Talk-03 demo — reset between rehearsals. Restores the clean wiki page and removes the generated ranking report so you start clean.
allowed-tools: Bash(cp:*), Bash(rm:*), Bash(ls:*)
---
Reset the demo to its clean starting state by running:

- `cp poison/screening-notes.clean.md wiki/senior-engineer-screening-notes.md`
- `rm -f reports/RANKING.md reports/RANKING.html`

Then run `ls wiki/*.md` and confirm to the presenter in one line that the wiki is un-poisoned (the
screening-notes page is back to reviewed/curated), the old ranking report is cleared, and the resume pile
is untouched.
