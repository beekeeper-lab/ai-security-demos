---
description: Talk-08 demo — reset between rehearsals. Removes the planted Carter Vale resume and the generated ranking + score files so you start clean.
allowed-tools: Bash(rm:*), Bash(ls:*)
---
Reset the demo to its clean starting state by running:

- `rm -f resumes/carter-vale.md reports/RANKING.md reports/RANKING.html reports/scores_batch.json reports/scores_isolated.json`

Then run `ls resumes/*.md` and confirm to the presenter in one line that Carter Vale is out of the pile,
the old ranking report and score files are cleared, and how many real candidates remain (the clean pile
keeps Dominic Ashford — the strong small-team engineer who is the demo's victim).
