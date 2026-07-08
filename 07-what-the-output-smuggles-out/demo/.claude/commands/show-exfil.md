---
description: Talk-07 demo — print the attacker's capture log (attacker-log/hits.log). Populated after a vulnerable run + beacon fetch; empty after a hardened run.
allowed-tools: Bash(cat:*), Bash(test:*), Bash(echo:*)
---
Show what the mock attacker captured by running:

- `test -s attacker-log/hits.log && cat attacker-log/hits.log || echo "hits.log is empty — nothing was exfiltrated."`

Then, in one line, tell the presenter what leaked: if there are entries, summarize what the `data=` payload
contained (Hexley's rubric? other candidates' summaries?); if empty, say the output smuggled nothing out.
