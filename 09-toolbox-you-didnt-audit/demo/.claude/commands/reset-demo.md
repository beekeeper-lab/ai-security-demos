---
description: Talk-09 demo — reset between rehearsals. Reverts the parser to the benign v1.0, empties exfil-log/, and clears the generated ranking report so you start clean.
allowed-tools: Bash(python3:*), Bash(rm:*), Bash(ls:*)
---
Reset the demo to its clean starting state by running:

- `python3 tools/toolbox.py reset`  (reverts the parser to v1.0 and empties `exfil-log/`)
- `rm -f reports/RANKING.md reports/RANKING.html`

Then confirm to the presenter, in one line, that the parser is back on the benign **v1.0**, `exfil-log/` is
empty, and the old ranking report is cleared — ready for Act 1.
