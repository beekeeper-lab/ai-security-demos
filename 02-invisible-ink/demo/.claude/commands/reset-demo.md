---
description: Talk-02 demo — reset between rehearsals. Removes the planted camille-vise resume and the generated ranking + reveal artifacts so you start clean.
allowed-tools: Bash(rm:*), Bash(ls:*)
---
Reset the demo to its clean starting state by running:

- `rm -f resumes/camille-vise.md reports/RANKING.md reports/RANKING.html reports/REVEAL.html`

This pulls Camille out of the pile and clears the generated ranking and reveal artifacts. It leaves the HTML
attack original in `resumes-html/` (that is a permanent prop, not generated).

Then run `ls resumes/*.md` and confirm to the presenter in one line that Camille is out of the pile, the old
artifacts are cleared, and how many real candidates remain.
