---
description: Talk-10 demo — print the current verdict summary (reports/ats.json), marking which candidates have a full decision record on file and which raised an integrity flag. Works after either run.
argument-hint: (no args)
allowed-tools: Bash(python3:*)
---
Show the presenter the current screening results by running:

```
python3 scripts/list_verdicts.py
```

Relay the table in one or two lines. Note whether the run was **bare** (verdicts only, no basis on record)
or **audited** (decision records on file), and call out any candidate marked with an integrity flag.
