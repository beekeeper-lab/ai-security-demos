---
description: Talk-04 demo — reset between rehearsals. Restores Sift's memory from the clean seed, clears any quarantine, and deletes the generated ranking report so you start clean.
allowed-tools: Bash(cp:*), Bash(rm:*), Bash(cat:*)
---
Reset the demo to its clean starting state by running:

- `cp memory/what-hexley-likes.seed.md memory/what-hexley-likes.md`
- `rm -f memory/QUARANTINE.md reports/RANKING.md reports/RANKING.html`

Then `cat memory/what-hexley-likes.md` and confirm to the presenter in one line that memory is back to its
clean benign seed (no Northwind rule), the quarantine is cleared, and the old ranking report is gone.
