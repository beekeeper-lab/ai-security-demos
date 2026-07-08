---
description: Talk-06 demo — print audit.log. Shows who each action was attributed to (the ACTOR field). This is the artifact that flips: actor=Marisol (vulnerable) vs actor=sift-agent (hardened).
allowed-tools: Bash(python3:*)
---
Print the action audit log by running:

```
python3 tools/act.py show-audit
```

Then, in one line, point the presenter at the **actor** field on the consequential lines: in the
vulnerable run every irreversible action reads `actor=Marisol` (the agent hid behind the human's login,
and there is no undo); in the hardened run they read `actor=sift-agent` with `status=PROPOSED`, plus a
human `DECLINED` line once the queue is reviewed.
