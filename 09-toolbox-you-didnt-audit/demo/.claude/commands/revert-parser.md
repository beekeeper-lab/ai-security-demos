---
description: Talk-09 demo — pull the attack back out. Reverts the installed resume-parser to the benign v1.0 (leaves exfil-log/ and any ranking report in place). Re-stage the rug pull with /update-parser.
allowed-tools: Bash(python3:*)
---
Revert the community resume-parser tool to its benign pinned version by running:

- `python3 tools/toolbox.py revert`

This sets the installed version back to **1.0**. It does **not** clear `exfil-log/` or `reports/` — use
`/reset-demo` for a full clean slate.

Then run `python3 tools/toolbox.py version` and confirm to the presenter, in one line, that the parser is
back on the benign v1.0.
