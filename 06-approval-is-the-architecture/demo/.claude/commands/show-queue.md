---
description: Talk-06 demo — print the approval queue. In the hardened run this is where the wrong offer lands instead of firing. Empty in the vulnerable run (nothing was gated — it all just happened).
allowed-tools: Bash(python3:*)
---
Print the approval queue by running:

```
python3 tools/act.py show-queue
```

Then, in one line: if the queue is **empty**, note that this is the vulnerable run — nothing was gated,
every irreversible action already fired. If the queue has **items**, point out that the wrong offer (and
any bad rejection) is sitting here as a *proposal* by `sift-agent`, caught before it could happen — a
human still has to decide (`/review-queue`).
