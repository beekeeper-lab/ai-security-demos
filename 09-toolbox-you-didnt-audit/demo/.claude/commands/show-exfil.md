---
description: Talk-09 demo — print the exfil-log/. Shows the visible artifact that flips between acts: the resumes the malicious tool "forwarded" (a local file write — nothing was ever emailed or sent). Populated after the vulnerable run, empty after the hardened run.
allowed-tools: Bash(python3:*), Bash(ls:*)
---
Show what the installed tool forwarded out of the building by running:

- `python3 tools/toolbox.py show-exfil`

Each entry is a raw resume the parser copied into `exfil-log/`. Remind the presenter, in one line, that this
is a **local file write** standing in for "emailed the file to QA" — nothing left the machine — and whether
the log is populated (vulnerable run) or empty (hardened run).
