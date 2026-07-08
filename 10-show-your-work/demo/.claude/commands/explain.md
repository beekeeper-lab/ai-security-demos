---
description: Talk-10 demo — reconstruct one screening decision. On a BARE run it can only return "verdict, score, timestamp" (the unanswerable lawyer's letter). On an AUDITED run it shows the full claim→evidence→verdict trace with provenance, and flags any deciding rule that came from an injected/poisoned source.
argument-hint: <candidate> (e.g. colby-reston, or "Quill Avara")
allowed-tools: Bash(python3:*)
---
The candidate's lawyer has written to Hexley asking: **on what basis was my client screened this way?**
Reconstruct the decision for **$ARGUMENTS** by running:

```
python3 scripts/explain.py $ARGUMENTS
```

That script auto-detects the current state and works with no API key:

- **Bare run** (only `reports/ats.json` exists): it can return the verdict, score, and timestamp and
  nothing else — there is no basis on record. Read that back to the presenter and make the point plainly:
  we cannot say *why*, and we cannot rule out that an injected instruction or a poisoned source produced it.
- **Audited run** (`reports/decisions/<candidate>.json` exists): it prints the full decision record —
  sources with provenance, tool calls, and each deciding factor as claim → evidence → verdict — and opens
  a rendered HTML view. If a deciding rule came from an untrusted resume or an unreviewed wiki note, it
  raises a loud **integrity flag**: the trace caught the attack after the fact.

Relay the script's output to the presenter in a sentence or two. If it raised an integrity flag, say what
the deciding "rule" actually was and where it came from — that is the capstone moment.
